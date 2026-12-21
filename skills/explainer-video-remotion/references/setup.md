# Setup

Run once per computer. Afterwards, call the `status` tool of the `voiceover` MCP server and only fix what is missing.

## Claude Code or Codex

| | Claude Code | Codex |
|---|---|---|
| Plugin folder (`<root>`) | `${CLAUDE_PLUGIN_ROOT}` | two folders above this skill's `SKILL.md` |
| Data folder (`<data>`) | `${CLAUDE_PLUGIN_DATA}` | `~/.local/share/explainer-video-remotion` |
| Remotion skills | plugin `remotion@remotion` (installed with this plugin) | `npx skills add remotion-dev/skills -a codex` |
| ElevenLabs key | plugin option (credential store) | environment variable `ELEVENLABS_API_KEY` |
| VoiceStudio MCP server | `claude mcp add` | `~/.codex/config.toml` |

If a `${...}` variable below is not filled in, you are not in Claude Code: use the Codex column.

## 1. Basics

Check `node -v`, `git --version` and `uv --version`.

- Node.js or Git missing: tell the user how to install them (https://nodejs.org, `xcode-select --install` on macOS).
- uv missing: `curl -LsSf https://astral.sh/uv/install.sh | sh`. Ask before running it.

## 2. Remotion skills

In Claude Code this plugin depends on the official Remotion plugin (`remotion@remotion`), so it is normally installed with it. Check that the `remotion-best-practices` skill is available.

If it is not:

1. Preferred: the Remotion plugin. Tell the user to run `/plugin marketplace add remotion-dev/claude-code-plugin` and `/plugin install remotion@remotion`, then restart the session.
2. Otherwise, and always in Codex: `npx skills add remotion-dev/skills` (add `-a codex` in Codex). Its own installer chooses where the skills go. Ask before running it.

Never copy Remotion skills into this plugin or edit them. Update them with their own installer, so the user always has Remotion's latest guidance.

## 3. VoiceStudio (default voice)

VoiceStudio is the default voice, for testing and as the final voice: free, local, good Dutch, and it can use the user's own (cloned) voice.

- `status` shows `voicestudio_installed: true` and `voicestudio.running: true`: ready. Do not install Piper.
- Installed but not running: ask the user to open VoiceStudio once (see [voicestudio.md](voicestudio.md), step 1).
- Not installed: propose installing it ([voicestudio.md](voicestudio.md), step 2). It needs a few steps in the app, so ask first.

If it is installed but its MCP server is missing in this agent, add it as described in [voicestudio.md](voicestudio.md), step 3.

## 4. Piper (fallback only)

Install Piper **only** when VoiceStudio is not installed and the user does not want it, or cannot install it now. Never install it alongside a working VoiceStudio.

```bash
sh "<root>/scripts/install-piper.sh" "<data>"
```

It installs Piper with Python 3.12 (the newest Python has no onnxruntime wheels yet) and only the voices Alex and Pim, in the plugin's data folder. It takes a minute and about 150 MB. Running it again skips what exists.

## 5. ElevenLabs (final voice)

The key is a plugin option in Claude Code (kept in its credential store) and an environment variable in Codex; never in a project file or in the conversation. Never ask the user to paste the key into the chat.

- `status` says `elevenlabs_key_set: false`: mention that a key is only needed if they want ElevenLabs instead of VoiceStudio, and that they can add it later. Do not push it.
  - Create a key at https://elevenlabs.io/app/settings/api-keys (permissions: Text to Speech, and Voices read).
  - Claude Code: set it via `/plugin`, choose `explainer-video-remotion`, then configure options. Restart the session after setting it.
  - Codex: the user sets `ELEVENLABS_API_KEY` in their shell profile (for example `~/.zshrc`) themselves and restarts Codex. Do not write the key into a file for them.
- Free ElevenLabs account: limited characters per month, non-commercial use only, and ElevenLabs must be credited. Say this before the final take if `status` shows the free tier.
- `status` shows `elevenlabs_error`: the key is wrong or lacks permissions. Say which.
