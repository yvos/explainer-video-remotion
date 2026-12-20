# explainer-video-remotion

Uitlegvideo's met voice-over, gemaakt door de officiële Remotion-skills. Deze plugin bouwt zelf geen video. Hij voegt alleen toe wat Remotion niet heeft:

- **Vragen vooraf:** onderwerp, doel, publiek en soort film. Formaat en lengte stelt de plugin zelf voor.
- **Huisstijl:** de eerste keer leg je samen een huisstijl vast. Volgende keren kies je een bewaarde huisstijl. Huisstijlen staan in `~/ExplainerVideoRemotion/huisstijlen/`.
- **Voice-over:**
  - een gratis teststem met Piper (Alex of Pim)
  - een definitieve stem met ElevenLabs
  - een uitspraaklijst die je achteraf nog kunt aanpassen; alleen de scènes die veranderen, worden opnieuw ingesproken

Al het andere doet Remotion: project opzetten, Studio, layout, animatie, geluidjes, ondertiteling en renderen. Als de plugin en Remotion elkaar tegenspreken, gaat Remotion voor.

## Installeren in Claude Code

```
/plugin marketplace add remotion-dev/claude-code-plugin
/plugin marketplace add yvos/explainer-video-remotion
/plugin install explainer-video-remotion@explainer-video-remotion
```

De officiële Remotion-plugin (`remotion@remotion`) komt automatisch mee. De ElevenLabs-sleutel vul je in bij de opties van de plugin (`/plugin` → explainer-video-remotion → opties). Je kunt dat ook later doen: tot die tijd werk je met Piper.

## Installeren in Codex

1. Voeg deze map toe als pluginmarketplace (`.agents/plugins/marketplace.json`) en installeer `explainer-video-remotion`.
2. Installeer de Remotion-skills met `npx skills add remotion-dev/skills -a codex`.
3. Zet voor de definitieve stem `ELEVENLABS_API_KEY` in je omgeving, bijvoorbeeld in `~/.zshrc`, en start Codex opnieuw.

## Wat je nodig hebt

- Node.js, Git en [uv](https://docs.astral.sh/uv/).
- Piper installeert de plugin zelf bij de eerste keer, met Python 3.12. Dat is ongeveer 150 MB.
- Voor de definitieve stem een ElevenLabs-account. Met een gratis account kun je maar een beperkt aantal tekens per maand gebruiken, alleen niet-commercieel, en moet je ElevenLabs vermelden.

## Gebruik

Zeg bijvoorbeeld: *"Maak met Remotion een uitlegvideo over hoe je je aanmeldt voor de cursus."*
