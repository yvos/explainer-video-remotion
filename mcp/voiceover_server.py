#!/usr/bin/env python3
"""Voice-over MCP server for explainer-video-remotion.

Makes audio files only: it never touches Remotion code. Remotion decides
how the audio is placed, timed and captioned.

Engines:
  piper       free, offline test voice (Alex or Pim), installed by scripts/install-piper.sh
  elevenlabs  final voice, API key from the plugin's userConfig (ELEVENLABS_API_KEY)
  voicestudio local voice from the VoiceStudio app (https://voicestudio.sh), through its
              `voicestudio` terminal command; free, offline, Dutch, own or designed voices

Project files (inside the Remotion project):
  voiceover/script.json      {"language": "nl", "scenes": [{"id": "intro", "text": "..."}]}
  voiceover/uitspraak.json   {"HBO": "haa-bee-oo", "Zuyd": {"piper": "zuid", "elevenlabs": "Zuid", "voicestudio": "Zuid"}}
  public/voiceover/<engine>/<scene-id>.<wav|mp3>
  public/voiceover/<engine>/cache.json
  public/voiceover/manifest.json   the active take, read by the Remotion composition

Standard library only. Speaks newline-delimited JSON-RPC (MCP stdio transport).
"""

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

SERVER_NAME = "voiceover"
SERVER_VERSION = "0.2.0"
API = "https://api.elevenlabs.io"
DEFAULT_MODEL = "eleven_multilingual_v2"


def data_dir():
    d = os.environ.get("CLAUDE_PLUGIN_DATA") or os.path.expanduser("~/.local/share/explainer-video-remotion")
    return d


def piper_dir():
    return os.path.join(data_dir(), "piper")


def api_key():
    k = (os.environ.get("ELEVENLABS_API_KEY") or "").strip()
    # An unset userConfig value can arrive as an unexpanded placeholder.
    if not k or k.startswith("${"):
        return None
    return k


def log(*a):
    print(*a, file=sys.stderr, flush=True)


# ---------- Piper ----------

def piper_voice_path(voice):
    name = voice if voice.startswith("nl_") else f"nl_NL-{voice}-medium"
    return os.path.join(piper_dir(), "voices", name + ".onnx"), name


def piper_installed_voices():
    vdir = os.path.join(piper_dir(), "voices")
    if not os.path.isdir(vdir):
        return []
    return sorted(f[:-5] for f in os.listdir(vdir) if f.endswith(".onnx"))


def piper_say(text, voice, out_path, length_scale=None, sentence_silence=None):
    py = os.path.join(piper_dir(), ".venv", "bin", "python")
    model, _ = piper_voice_path(voice)
    if not os.path.exists(py):
        raise RuntimeError("Piper is not installed. Run scripts/install-piper.sh first.")
    if not os.path.exists(model):
        raise RuntimeError(f"Piper voice not found: {model}")
    cmd = [py, "-m", "piper", "-m", model, "-f", out_path]
    if length_scale:
        cmd += ["--length-scale", str(length_scale)]
    if sentence_silence is not None:
        cmd += ["--sentence-silence", str(sentence_silence)]
    r = subprocess.run(cmd, input=text.encode("utf-8"), capture_output=True)
    if r.returncode != 0 or not os.path.exists(out_path):
        raise RuntimeError("Piper failed: " + r.stderr.decode("utf-8", "replace")[-800:])


# ---------- VoiceStudio ----------

VOICESTUDIO_APP_CLI = "/Applications/VoiceStudio.app/Contents/Resources/cli/voicestudio"
VOICESTUDIO_DOWNLOAD = "https://github.com/debpalash/VoiceStudio/releases/latest"
ENGINES = ("piper", "elevenlabs", "voicestudio")
EXT = {"piper": "wav", "elevenlabs": "mp3", "voicestudio": "wav"}


def voicestudio_cli():
    """Path of the `voicestudio` terminal command, or None when VoiceStudio is not installed."""
    for c in (os.environ.get("VOICESTUDIO_CLI"), shutil.which("voicestudio"),
              os.path.expanduser("~/.local/bin/voicestudio"), VOICESTUDIO_APP_CLI,
              os.path.expanduser("~" + VOICESTUDIO_APP_CLI)):
        if c and os.path.isfile(c) and os.access(c, os.X_OK):
            return c
    return None


def vs_run(args, timeout=900):
    cli = voicestudio_cli()
    if not cli:
        raise RuntimeError(f"VoiceStudio is not installed. Download: {VOICESTUDIO_DOWNLOAD}")
    r = subprocess.run([cli, "--json", *args], capture_output=True, timeout=timeout)
    out = r.stdout.decode("utf-8", "replace").strip()
    if r.returncode != 0:
        err = (r.stderr.decode("utf-8", "replace") or out).strip()
        raise RuntimeError("VoiceStudio: " + err[-800:])
    return json.loads(out) if out else {}


def vs_say(text, voice, out_path, language=None, speed=None, seed=None, instruct=None):
    """Speaks text with a saved VoiceStudio voice (name or id) into a WAV file."""
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    tmp = out_path + ".txt"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    args = ["speak", "--voice", voice, "--text-file", tmp, "-o", out_path, "--overwrite"]
    if language:
        args += ["--language", language]
    if speed:
        args += ["--speed", str(speed)]
    if seed is not None:
        args += ["--seed", str(seed)]
    if instruct:
        args += ["--instruct", instruct]
    try:
        vs_run(args)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    if not os.path.exists(out_path):
        raise RuntimeError("VoiceStudio made no audio file")


# ---------- ElevenLabs ----------

def el_request(method, path, body=None, query=None, raw=False):
    key = api_key()
    if not key:
        raise RuntimeError("No ElevenLabs API key is set. Claude Code: /plugin -> explainer-video-remotion -> configure options. Codex: set ELEVENLABS_API_KEY in the environment. Then restart the session.")
    url = API + path
    if query:
        url += "?" + urllib.parse.urlencode({k: v for k, v in query.items() if v is not None})
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("xi-api-key", key)
    if data is not None:
        req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=180) as resp:
            payload = resp.read()
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:800]
        raise RuntimeError(f"ElevenLabs {e.code}: {detail}")
    return payload if raw else json.loads(payload.decode("utf-8"))


def el_say(text, voice_id, out_path, model=None, voice_settings=None, previous_text=None, next_text=None, seed=None):
    body = {"text": text, "model_id": model or DEFAULT_MODEL}
    if voice_settings:
        body["voice_settings"] = voice_settings
    if previous_text:
        body["previous_text"] = previous_text
    if next_text:
        body["next_text"] = next_text
    if seed is not None:
        body["seed"] = seed
    audio = el_request("POST", f"/v1/text-to-speech/{voice_id}", body, {"output_format": "mp3_44100_128"}, raw=True)
    with open(out_path, "wb") as f:
        f.write(audio)


# ---------- project files ----------

def read_json(path, default=None):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, path)


def apply_pronunciation(text, lexicon, engine):
    """Replaces whole words by how they should be spoken. Longest entries first."""
    if not lexicon:
        return text
    items = []
    for word, say in lexicon.items():
        if isinstance(say, dict):
            say = say.get(engine, say.get("default"))
        if say:
            items.append((word, say))
    for word, say in sorted(items, key=lambda x: -len(x[0])):
        text = re.sub(r"(?<!\w)" + re.escape(word) + r"(?!\w)", say, text)
    return text


SAFE_ID = re.compile(r"^[A-Za-z0-9_-]+$")


# ---------- tools ----------

def tool_status(args):
    voices = piper_installed_voices()
    out = {
        "data_dir": data_dir(),
        "piper_installed": os.path.exists(os.path.join(piper_dir(), ".venv", "bin", "python")),
        "piper_voices": voices,
        "elevenlabs_key_set": bool(api_key()),
        "voicestudio_installed": bool(voicestudio_cli()),
    }
    if out["voicestudio_installed"]:
        try:
            st = vs_run(["status"], timeout=30)
            out["voicestudio"] = {"running": st.get("running"), "url": st.get("url"),
                                  "version": st.get("version"), "engine": st.get("engine")}
        except Exception as e:
            out["voicestudio_error"] = str(e)
    else:
        out["voicestudio_download"] = VOICESTUDIO_DOWNLOAD
    if out["elevenlabs_key_set"]:
        try:
            sub = el_request("GET", "/v1/user/subscription")
            out["elevenlabs"] = {
                "tier": sub.get("tier"),
                "characters_used": sub.get("character_count"),
                "character_limit": sub.get("character_limit"),
            }
        except Exception as e:  # key set but unusable
            out["elevenlabs_error"] = str(e)
    return out


def tool_list_elevenlabs_voices(args):
    search = args.get("search")
    if args.get("library"):
        res = el_request("GET", "/v1/shared-voices", query={
            "page_size": args.get("limit", 20),
            "language": args.get("language", "nl"),
            "search": search,
        })
        return [{
            "name": v.get("name"),
            "voice_id": v.get("voice_id"),
            "public_owner_id": v.get("public_owner_id"),
            "accent": v.get("accent"), "gender": v.get("gender"), "age": v.get("age"),
            "use_case": v.get("use_case"), "description": (v.get("description") or "")[:200],
            "preview_url": v.get("preview_url"),
        } for v in res.get("voices", [])]
    res = el_request("GET", "/v2/voices", query={"page_size": args.get("limit", 30), "search": search})
    return [{
        "name": v.get("name"),
        "voice_id": v.get("voice_id"),
        "category": v.get("category"),
        "labels": v.get("labels"),
        "preview_url": v.get("preview_url"),
    } for v in res.get("voices", [])]


def tool_list_voicestudio_voices(args):
    res = vs_run(["voices", "list"], timeout=60)
    return [{
        "name": v.get("name"), "id": v.get("id"), "kind": v.get("kind"),
        "language": v.get("language"), "description": (v.get("description") or "")[:200],
        "demo": bool(v.get("is_demo")),
    } for v in (res if isinstance(res, list) else res.get("voices", []))]


def tool_add_library_voice(args):
    owner, vid = args["public_owner_id"], args["voice_id"]
    name = args.get("name") or vid
    res = el_request("POST", f"/v1/voices/add/{owner}/{vid}", {"new_name": name})
    return {"voice_id": res.get("voice_id", vid), "name": name}


def tool_make_samples(args):
    engine = args["engine"]
    text = args["text"]
    out_dir = os.path.abspath(os.path.expanduser(args["out_dir"]))
    os.makedirs(out_dir, exist_ok=True)
    made = []
    for voice in args["voices"]:
        label = re.sub(r"[^A-Za-z0-9_-]+", "-", voice)
        if engine == "piper":
            path = os.path.join(out_dir, f"piper-{label}.wav")
            piper_say(text, voice, path, args.get("length_scale"))
        elif engine == "elevenlabs":
            path = os.path.join(out_dir, f"elevenlabs-{label}.mp3")
            el_say(text, voice, path, args.get("model"), args.get("voice_settings"))
        elif engine == "voicestudio":
            path = os.path.join(out_dir, f"voicestudio-{label}.wav")
            vs_say(text, voice, path, args.get("language", "nl"), args.get("speed"),
                   args.get("seed"), args.get("instruct"))
        else:
            raise RuntimeError("engine must be piper, elevenlabs or voicestudio")
        made.append({"voice": voice, "file": path})
    return made


def tool_generate_voiceover(args):
    project = os.path.abspath(os.path.expanduser(args["project_dir"]))
    engine = args["engine"]
    voice = args["voice"]
    if engine not in ENGINES:
        raise RuntimeError("engine must be piper, elevenlabs or voicestudio")

    script = read_json(os.path.join(project, "voiceover", "script.json"))
    if not script or not script.get("scenes"):
        raise RuntimeError("voiceover/script.json is missing or has no scenes")
    lexicon = read_json(os.path.join(project, "voiceover", "uitspraak.json"), {})

    settings = {
        "engine": engine,
        "voice": voice,
        "model": args.get("model") or (DEFAULT_MODEL if engine == "elevenlabs" else None),
        "length_scale": args.get("length_scale"),
        "sentence_silence": args.get("sentence_silence"),
        "voice_settings": args.get("voice_settings"),
        "seed": args.get("seed"),
    }
    if engine == "voicestudio":
        settings["language"] = script.get("language") or "nl"
        settings["speed"] = args.get("speed")
        settings["instruct"] = args.get("instruct")

    take_dir = os.path.join(project, "public", "voiceover", engine)
    os.makedirs(take_dir, exist_ok=True)
    cache_path = os.path.join(take_dir, "cache.json")
    cache = read_json(cache_path, {})
    redo = set(args.get("redo") or [])
    force = bool(args.get("force"))
    ext = EXT[engine]

    scenes = script["scenes"]
    spoken = [apply_pronunciation(s["text"], lexicon, engine) for s in scenes]
    report, manifest_scenes = [], []
    for i, s in enumerate(scenes):
        sid = s["id"]
        if not SAFE_ID.match(sid):
            raise RuntimeError(f"scene id '{sid}' may contain only letters, digits, - and _")
        file_rel = f"voiceover/{engine}/{sid}.{ext}"
        file_abs = os.path.join(project, "public", file_rel)
        h = hashlib.sha256(json.dumps([settings, spoken[i]], sort_keys=True).encode("utf-8")).hexdigest()[:16]
        up_to_date = cache.get(sid) == h and os.path.exists(file_abs)
        wanted = force or (sid in redo) or not up_to_date
        if wanted:
            log(f"voiceover: {engine} {sid}")
            if engine == "piper":
                piper_say(spoken[i], voice, file_abs, settings["length_scale"], settings["sentence_silence"])
            elif engine == "voicestudio":
                vs_say(spoken[i], voice, file_abs, settings["language"], settings["speed"],
                       settings["seed"], settings["instruct"])
            else:
                el_say(spoken[i], voice, file_abs, settings["model"], settings["voice_settings"],
                       spoken[i - 1] if i > 0 else None,
                       spoken[i + 1] if i + 1 < len(spoken) else None,
                       settings["seed"])
            cache[sid] = h
            write_json(cache_path, cache)
        report.append({"id": sid, "status": "generated" if wanted else "unchanged"})
        manifest_scenes.append({"id": sid, "text": s["text"], "spoken": spoken[i], "file": file_rel})

    # Drop cache entries of scenes that no longer exist.
    ids = {s["id"] for s in scenes}
    cache = {k: v for k, v in cache.items() if k in ids}
    write_json(cache_path, cache)

    manifest = {"engine": engine, "voice": voice, "model": settings["model"], "scenes": manifest_scenes}
    write_json(os.path.join(project, "public", "voiceover", "manifest.json"), manifest)
    return {"manifest": "public/voiceover/manifest.json", "scenes": report}


TOOLS = {
    "status": (tool_status, "Reports whether Piper and its voices are installed, whether an ElevenLabs key is set (with credits used and limit) and whether VoiceStudio is installed and running.", {
        "type": "object", "properties": {}}),
    "list_elevenlabs_voices": (tool_list_elevenlabs_voices, "Lists ElevenLabs voices in the user's account, or with library=true searches the public voice library (default language nl). Each voice has a preview_url to listen to.", {
        "type": "object", "properties": {
            "search": {"type": "string"},
            "library": {"type": "boolean", "description": "Search the public voice library instead of the account."},
            "language": {"type": "string", "description": "Library only. Default nl."},
            "limit": {"type": "integer"}}}),
    "list_voicestudio_voices": (tool_list_voicestudio_voices, "Lists the voices saved in the user's VoiceStudio app (cloned, designed and demo voices). Use a voice's name or id as the voice for engine voicestudio.", {
        "type": "object", "properties": {}}),
    "add_library_voice": (tool_add_library_voice, "Adds a voice from the public ElevenLabs library to the user's account, so it can be used for speech.", {
        "type": "object", "required": ["public_owner_id", "voice_id"], "properties": {
            "public_owner_id": {"type": "string"}, "voice_id": {"type": "string"}, "name": {"type": "string"}}}),
    "make_samples": (tool_make_samples, "Speaks the same short text with several voices, so the user can compare them. Piper voices: alex, pim. ElevenLabs: voice ids. VoiceStudio: saved voice names or ids.", {
        "type": "object", "required": ["engine", "voices", "text", "out_dir"], "properties": {
            "engine": {"type": "string", "enum": list(ENGINES)},
            "language": {"type": "string", "description": "VoiceStudio only. Default nl."},
            "speed": {"type": "number", "description": "VoiceStudio only. 0.5-2.0, default 1.0."},
            "seed": {"type": "integer", "description": "VoiceStudio only."},
            "instruct": {"type": "string", "description": "VoiceStudio only. Style instruction, such as 'calm narrator'."},
            "voices": {"type": "array", "items": {"type": "string"}},
            "text": {"type": "string"},
            "out_dir": {"type": "string", "description": "Absolute folder for the sample files."},
            "length_scale": {"type": "number", "description": "Piper only. >1 slower, <1 faster."},
            "model": {"type": "string"},
            "voice_settings": {"type": "object"}}}),
    "generate_voiceover": (tool_generate_voiceover, "Speaks voiceover/script.json of a Remotion project, one audio file per scene, after applying voiceover/uitspraak.json. Only scenes whose spoken text or voice settings changed are made again. Writes public/voiceover/manifest.json, the take the composition plays.", {
        "type": "object", "required": ["project_dir", "engine", "voice"], "properties": {
            "project_dir": {"type": "string", "description": "Absolute path of the Remotion project."},
            "engine": {"type": "string", "enum": list(ENGINES)},
            "voice": {"type": "string", "description": "Piper: alex or pim. ElevenLabs: voice id. VoiceStudio: saved voice name or id."},
            "redo": {"type": "array", "items": {"type": "string"}, "description": "Scene ids to make again even if unchanged, for a new take. Changed scenes are always made."},
            "force": {"type": "boolean", "description": "Make every scene again."},
            "model": {"type": "string", "description": f"ElevenLabs model. Default {DEFAULT_MODEL}."},
            "length_scale": {"type": "number", "description": "Piper only. >1 slower, <1 faster."},
            "sentence_silence": {"type": "number", "description": "Piper only. Seconds of silence after each sentence."},
            "voice_settings": {"type": "object", "description": "ElevenLabs voice_settings, such as stability, similarity_boost, style, speed."},
            "seed": {"type": "integer", "description": "ElevenLabs and VoiceStudio. Same seed gives more consistent takes."},
            "speed": {"type": "number", "description": "VoiceStudio only. 0.5-2.0, default 1.0."},
            "instruct": {"type": "string", "description": "VoiceStudio only. Style instruction, such as 'calm narrator'."}}}),
}


def handle(msg):
    method = msg.get("method")
    mid = msg.get("id")
    if mid is None:
        return None  # notification
    if method == "initialize":
        pv = (msg.get("params") or {}).get("protocolVersion", "2025-06-18")
        return {"jsonrpc": "2.0", "id": mid, "result": {
            "protocolVersion": pv,
            "capabilities": {"tools": {}},
            "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION}}}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": mid, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": [
            {"name": n, "description": d, "inputSchema": s} for n, (_, d, s) in TOOLS.items()]}}
    if method == "tools/call":
        p = msg.get("params") or {}
        name = p.get("name")
        if name not in TOOLS:
            return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32602, "message": f"unknown tool {name}"}}
        try:
            out = TOOLS[name][0](p.get("arguments") or {})
            text, is_error = json.dumps(out, ensure_ascii=False, indent=2), False
        except Exception as e:
            text, is_error = f"Error: {e}", True
        return {"jsonrpc": "2.0", "id": mid, "result": {
            "content": [{"type": "text", "text": text}], "isError": is_error}}
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"method not found: {method}"}}


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        reply = handle(msg)
        if reply is not None:
            sys.stdout.write(json.dumps(reply, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
