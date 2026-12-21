# House style

A house style is saved once and reused for every next video. It holds **data only**: what the brand is. How it looks in motion is Remotion's work.

## Where

`~/ExplainerVideoRemotion/huisstijlen/<slug>/`, outside any project, so the user can find, copy and share it:

```
huisstijl.json
logo/            logo files as supplied (svg preferred, else png)
fonts/           local font files, if any
voorbeelden/     approved stills (the chosen visual direction)
```

## huisstijl.json

```json
{
  "name": "Zuyd",
  "colors": {
    "primary": "#...",
    "secondary": "#...",
    "accent": "#...",
    "background": "#...",
    "text": "#..."
  },
  "fonts": {
    "heading": { "family": "...", "source": "google | local", "file": "fonts/..." },
    "body":    { "family": "...", "source": "google | local", "file": "fonts/..." }
  },
  "logo": { "main": "logo/...", "light": "logo/...", "rules": "e.g. not smaller than 120 px wide" },
  "tone": { "address": "je | u", "register": "friendly | formal | light", "notes": "" },
  "voice": { "piper": "alex | pim", "voicestudio": { "voice": "", "seed": 0, "speed": 1.0, "instruct": "" }, "elevenlabs": { "voice_id": "", "name": "", "model": "" } },
  "sound": { "sfx": "none | subtle | clear", "music": "" },
  "visual_direction": { "summary": "", "stills": ["voorbeelden/..."] },
  "fixed_parts": { "intro": "", "outro": "", "credits": "" },
  "sources": ["website or brand guide the values came from"]
}
```

Leave unknown fields out instead of guessing.

## The first time: make it together

Be more explicit than in later videos.

1. Ask for the sources: a brand guide (pdf), a website, a logo file, an earlier video.
2. Read them and propose values: colors as hex codes, fonts, logo version, tone. Say where each value came from. Ask only about what the sources leave open.
3. Check that fonts are usable: Google Fonts, or a local file the user is allowed to use (`google-fonts.md` and `local-fonts.md` in `remotion-markup`).
4. Let Remotion make a still with the house style applied (title, body text, logo, colors), and get approval.
5. Save the folder. After the visual-style step, save the chosen direction and stills in it too.

## Later videos

- List the saved house styles and ask which one, or whether to make a new one.
- Load `huisstijl.json` and hand the values to Remotion. Ask only what the video needs that the house style lacks.
- If the user changes something that should hold for next time (a color, the voice, the tone), ask whether to save it in the house style.
