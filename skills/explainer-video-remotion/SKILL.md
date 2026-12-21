---
name: explainer-video-remotion
description: Start here for ANY request to make a new video, film, filmpje, clip, animation or explainer (uitlegvideo, uitlegfilm) with Remotion, in any language, for example "ik wil met remotion een film maken" or "make a video with Remotion". Load this skill BEFORE remotion-create or remotion-best-practices when a new video is requested: it asks the questions first (topic, goal, audience, house style, visual style, voice) and then hands the building to the official Remotion skills itself. Also use it to set up or reuse a house style (huisstijl) for Remotion videos, for a voice-over with a local VoiceStudio voice (default; own, cloned or designed), ElevenLabs, or Piper as fallback, and to change the pronunciation, text or voice of such a video afterwards. Not for editing code of an existing Remotion video without voice-over: that goes to the Remotion skills directly.
---

# Explainer video with Remotion

## The rule that comes first

**Remotion builds the video. This skill does not.**
The official Remotion skills (the plugin `remotion@remotion` in Claude Code, `npx skills add remotion-dev/skills` in Codex) are the authority on everything in the video: project setup, Studio, layout, text size, animation, scenes, transitions, Elements, sound effects, timing, captions and rendering.

- Before writing or changing any Remotion code, load `remotion-best-practices` and follow where it routes you.
- This skill gives no instructions about layout, motion, timing or code. If anything here seems to conflict with a Remotion skill, **the Remotion skill wins.**
- Do not replace something Remotion has with a home-made version: no own caption system, no own sound library, no own scene templates.
- This skill only supplies **data and files** to Remotion: answers to questions, a house style (colors, fonts, logo, tone) and voice-over audio. What Remotion does with them is Remotion's call.
- Do not route to the `explainer-video-hyperframes` skill (formerly `explainer-video`) or to HyperFrames. That is a different toolchain.

What this skill adds, because Remotion has no skill for it:

| Adds | Where |
|---|---|
| Setup check: Remotion plugin, VoiceStudio, ElevenLabs key, Piper only as fallback | [setup.md](references/setup.md) |
| The questions before building | [questions.md](references/questions.md) |
| A house style that is saved and reused | [house-style.md](references/house-style.md) |
| Voice-over: VoiceStudio (default, test and final), ElevenLabs final voice, Piper fallback, pronunciation list | [voice.md](references/voice.md) |
| VoiceStudio: install, MCP server for Claude Code, Codex and T3 Code, use | [voicestudio.md](references/voicestudio.md) |

Speak the user's language (usually Dutch). Use the `AskUserQuestion` tool for choices where it is available.

## Workflow

Copy this checklist and keep it current:

```
- [ ] 1. Setup checked
- [ ] 2. First questions answered
- [ ] 3. House style chosen or made and saved
- [ ] 4. Remotion project created, Studio open
- [ ] 5. Visual style chosen from Remotion stills
- [ ] 6. Material gathered
- [ ] 7. Script and pronunciation list approved
- [ ] 8. Voice chosen, scenes built with VoiceStudio voice-over
- [ ] 9. Final voice (VoiceStudio or ElevenLabs), captions, render
```

### 1. Setup
Follow [setup.md](references/setup.md). Do it once per computer; afterwards only check status.

### 2. First questions
Ask the first round from [questions.md](references/questions.md) in **one** go. Propose format and length yourself instead of asking.

### 3. House style
Follow [house-style.md](references/house-style.md): pick a saved house style, or make one together the first time and save it.

### 4. Project and Studio
Hand over to Remotion: load `remotion-best-practices`, which routes to `remotion-create` and `remotion-studio`. Studio stays open so the user sees the video grow. Tell Remotion the format, length goal and house-style values.

### 5. Visual style
Let Remotion make 2 or 3 visual directions of **the same scene** as stills, built and rendered the Remotion way (`remotion-markup`, `remotion-render`). Where it fits, Remotion may use Elements (`remotion-elements`). Show the stills and let the user choose. If the user has an example video they like, use it as the starting point for one direction. Save the chosen direction in the house style if the user wants to reuse it.

### 6. Material
Ask the material questions from [questions.md](references/questions.md). Put supplied files where Remotion's skills say assets go.

### 7. Script and pronunciation
Write the script per scene in `voiceover/script.json` and the pronunciation list in `voiceover/uitspraak.json`, following "Writing for the voice" in [voice.md](references/voice.md): numbers, dates, codes and names go in the list before the first take. Show the script readably and get approval. Tell the user that **pronunciation and text can still be changed afterwards**: only the affected scenes are spoken again, and the timing follows.

### 8. Test voice and building
- VoiceStudio is the default voice ([voice.md](references/voice.md)). Make samples of 2 or 3 VoiceStudio voices (the user's own clone first, if there is one) and let the user choose.
- Generate the voice-over with `generate_voiceover` (engine `voicestudio`, a fixed `seed`). When the user wants to hear only part first, speak those scenes first.
- Only if VoiceStudio is not installed and the user does not want it: use Piper as a fallback test voice ([setup.md](references/setup.md), Piper).
- Ask about animation sounds (default: subtle). Remotion's `sfx.md` decides how they are added.
- Remotion builds the scenes. Tell Remotion: one audio file per scene is listed in `public/voiceover/manifest.json`, and each scene should last as long as its audio. How to do that is Remotion's call (see `calculate-metadata.md` in `remotion-markup`).

### 9. Final
- The VoiceStudio take is normally the final voice. Ask only whether the user wants ElevenLabs (paid) instead; then let them choose from samples ([voice.md](references/voice.md)) and generate again with engine `elevenlabs`. The manifest points to the latest take; the scenes follow its durations.
- Captions: switchable by default (a subtitle track plus `.srt` and `.vtt` files), not burned in, unless the user asks otherwise. Follow `remotion-captions`; the manifest has the exact text of every scene.
- Ask the delivery questions from [questions.md](references/questions.md), then render with `remotion-render`.

## Changes afterwards

- **Pronunciation or text:** edit `voiceover/uitspraak.json` or `voiceover/script.json`, then run `generate_voiceover` again with the same engine and voice. Only changed scenes are spoken again.
- **Another voice:** run `generate_voiceover` with the other voice. Both takes stay on disk; the manifest points to the latest.
- **Anything visual:** that is Remotion work; load `remotion-best-practices`.
