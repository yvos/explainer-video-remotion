# Voice-over

Remotion has no text-to-speech skill, so this plugin supplies the audio through its `voiceover` MCP server. It only writes audio files and a manifest; Remotion decides how they are played, timed and captioned.

## Files in the Remotion project

**`voiceover/script.json`**: the narration, one entry per scene. Scene ids use letters, digits, `-` and `_` only, and match the scene ids in the composition.

```json
{
  "language": "nl",
  "scenes": [
    { "id": "intro", "text": "Welkom! In twee minuten zie je hoe je je aanmeldt." },
    { "id": "stap-1", "text": "Ga eerst naar de website van het HBO-loket." }
  ]
}
```

**`voiceover/uitspraak.json`**: how words must be spoken. Whole words only, case-sensitive. A value is a string for every engine, or per engine:

```json
{
  "HBO": "haa-bee-oo",
  "Zuyd": { "piper": "zuid", "elevenlabs": "Zuid", "voicestudio": "Zuid" }
}
```

The spoken text changes; the text in the manifest (for captions) stays as written.

## Writing for the voice

Most pronunciation problems are solved in the text, before any setting. Write the script to be heard, then let `voiceover/uitspraak.json` handle the words that still go wrong.

- **Write numbers, dates and abbreviations out** in the spoken text: "19 april" as "negentien april", "2027" as "twintig zevenentwintig", "5.3" as "vijf punt drie", "142" as "honderdtweeënveertig". Check every number and date in the script, not only the ones that sounded wrong once.
- **Spell names and terms phonetically** in `voiceover/uitspraak.json`: "Moodle" as "Moedl", "H5P" as "haa-vijf-pee", "DLO" as "dee-el-oo".
- **Steer stress with an accent** ("Avétika") and syllables with hyphens ("ac-cep-ta-tie-om-ge-ving"). Split long compounds when the voice swallows them.
- **Use punctuation for pauses:** a comma gives a short pause, a full stop a longer one. Split a long sentence when the voice rushes or stumbles.
- **Change the word** when a term stays hard after two tries: choose a synonym the voice speaks well, with the user's approval of the changed script.
- **Codes and file names** ("01A", "#CleanUp") always need an entry: "nul één A".

When the user hears a word wrong, add it to `voiceover/uitspraak.json` and speak only the affected scene or passage again.

**Output**, made by `generate_voiceover`:

```
public/voiceover/piper/<id>.wav
public/voiceover/elevenlabs/<id>.mp3
public/voiceover/voicestudio/<id>.wav
public/voiceover/manifest.json      the active take
```

`manifest.json` lists per scene: `id`, `text` (as written), `spoken` (after the pronunciation list) and `file` (relative to `public/`, for `staticFile()`). Tell Remotion that each scene lasts as long as its audio, so a new take or a changed sentence reflows the timing without manual work.

## Default voice: VoiceStudio

The default for testing and for the final take. Free and local, good for Dutch. It can use the user's own (cloned) voice or a designed voice. Setup and rules (licence, consent): [voicestudio.md](voicestudio.md).

1. Check `status`: `voicestudio_installed` and `voicestudio.running`. Missing: offer the setup in [voicestudio.md](voicestudio.md).
2. `list_voicestudio_voices`, then `make_samples` with engine `voicestudio` and 2 or 3 voices. Let the user choose. No suitable voice: see [voicestudio.md](voicestudio.md) (own recording or a designed voice).
3. `generate_voiceover` with engine `voicestudio`, the voice name or id and a fixed `seed`. Optional: `speed`, `instruct`.
4. For a commercial video, check the speech model's licence first: the default model is non-commercial only.

## Fallback test voice: Piper

Only when VoiceStudio is not installed and the user does not want it (see [setup.md](setup.md), Piper).

1. `make_samples` with engine `piper`, voices `["alex", "pim"]`, one short sentence from the script, and `out_dir` a `samples` folder in the project.
2. Show both samples so the user can play them, and let the user choose. Offer a slower or faster tempo (`length_scale`, for example 1.1 or 0.9).
3. `generate_voiceover` with engine `piper` and the chosen voice.

## Final voice: ElevenLabs (optional)

1. Check `status`. No key: see [setup.md](setup.md). Free tier: mention its limits before spending credits on the whole script.
2. Find voices: `list_elevenlabs_voices` for the account, or with `library: true` (language `nl`) for the public library. Each has a `preview_url`.
3. Make samples of 2 or 3 candidates with `make_samples`, with a sentence from the script, and let the user choose. A library voice must be added first with `add_library_voice`.
4. `generate_voiceover` with engine `elevenlabs` and the voice id. It passes the neighboring scenes' text, so the voice stays consistent across scenes. Use the same `seed` for every run of one video.
5. Save the chosen voice in the house style if the user wants to reuse it.

## Changing afterwards

- After editing the script or the pronunciation list, run `generate_voiceover` again with the same engine and voice. Only scenes whose spoken text or settings changed are made again. The tool reports which.
- A scene sounds wrong without any text change: run again with `redo: ["<id>"]` for a new take of only that scene.
- Changing voice or settings remakes every scene of that engine.

## Credits

A free ElevenLabs account requires crediting ElevenLabs and allows only non-commercial use. Add the credit to the outro or the description when the final take was made with a free account.
