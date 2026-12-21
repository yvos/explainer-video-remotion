# explainer-video-remotion

Uitlegvideo's met voice-over, gemaakt door de officiële Remotion-skills. Deze plugin bouwt zelf geen video. Hij voegt alleen toe wat Remotion niet heeft:

- **Vragen vooraf:** onderwerp, doel, publiek en soort film. Formaat en lengte stelt de plugin zelf voor.
- **Huisstijl:** de eerste keer leg je samen een huisstijl vast. Volgende keren kies je een bewaarde huisstijl. Huisstijlen staan in `~/ExplainerVideoRemotion/huisstijlen/`.
- **Voice-over:**
  - standaard een lokale stem met [VoiceStudio](https://voicestudio.sh): gratis, op je eigen computer, ook met je eigen of een ontworpen stem; voor de test en de definitieve versie
  - desgewenst een definitieve stem met ElevenLabs
  - Piper (Alex of Pim) alleen als terugval, als VoiceStudio er niet is
  - een uitspraaklijst die je achteraf nog kunt aanpassen; alleen de scènes die veranderen, worden opnieuw ingesproken

Al het andere doet Remotion: project opzetten, Studio, layout, animatie, geluidjes, ondertiteling en renderen. Als de plugin en Remotion elkaar tegenspreken, gaat Remotion voor.

## Installeren in Claude Code

```
/plugin marketplace add remotion-dev/claude-code-plugin
/plugin marketplace add yvos/explainer-video-remotion
/plugin install explainer-video-remotion@explainer-video-remotion
```

De officiële Remotion-plugin (`remotion@remotion`) komt automatisch mee. De ElevenLabs-sleutel vul je in bij de opties van de plugin (`/plugin` → explainer-video-remotion → opties). Die is alleen nodig als je ElevenLabs wilt gebruiken; standaard werk je met VoiceStudio.

## Installeren in Codex

Voer in de terminal uit:

```bash
# 1. Remotion-skills (de officiële Remotion-plugin is er alleen voor Claude Code)
npx skills add remotion-dev/skills -g -a codex

# 2. Deze plugin
codex plugin marketplace add yvos/explainer-video-remotion
codex plugin add explainer-video-remotion@explainer-video-remotion
```

Wil je later de definitieve stem van ElevenLabs gebruiken, zet dan je sleutel in `~/.zshrc` en start Codex opnieuw:

```bash
export ELEVENLABS_API_KEY="..."
```

Zonder sleutel werk je met VoiceStudio.

## Wat je nodig hebt

- Node.js, Git en [uv](https://docs.astral.sh/uv/).
- Piper installeert de plugin alleen als VoiceStudio er niet is en je die ook niet wilt, met Python 3.12. Dat is ongeveer 150 MB.
- Optioneel [VoiceStudio](https://github.com/debpalash/VoiceStudio/releases/latest) voor een lokale stem. Op een Mac met Homebrew kan de plugin het voor je installeren. Daarna open je de app één keer en download je het spraakmodel. De plugin zet ook de MCP-server van VoiceStudio klaar, voor Claude Code, Codex of T3 Code. Let op: het standaardmodel mag je alleen niet-commercieel gebruiken.
- Voor de definitieve stem een ElevenLabs-account. Met een gratis account kun je maar een beperkt aantal tekens per maand gebruiken, alleen niet-commercieel, en moet je ElevenLabs vermelden.

## Gebruik

Zeg bijvoorbeeld: *"Ik wil met Remotion een film maken"* of *"Maak met Remotion een uitlegvideo over hoe je je aanmeldt voor de cursus."*
