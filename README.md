# ETHICA: A Philosophical RPG

A browser-based Pokemon-style RPG where 38 philosophers from a graduate ethics field exam are AI-backed NPCs. Players explore an abstract philosophical landscape, converse with philosophers, and engage in AI-judged philosophical debate battles.

## Prerequisites

Ethica uses the [Claude CLI](https://docs.anthropic.com/en/docs/claude-code) to power all AI interactions — every philosopher NPC and battle judge is a Claude subprocess. You'll need:

1. **Node.js** (v18+)
2. **Claude CLI** installed and authenticated:
   ```bash
   npm install -g @anthropic-ai/claude-code
   claude  # Follow prompts to authenticate
   ```
3. An active **Claude Pro or Max subscription** (the game spawns `claude -p` subprocesses; no API key needed)

## Quick Start

```bash
git clone https://github.com/cameronpattison/ethica.git
cd ethica/server
npm install
npm start
```

Open [http://localhost:3000](http://localhost:3000) in your browser. The server serves the game client directly.

## How It Works

The server spawns Claude CLI subprocesses (`claude -p`) to power philosopher dialogue and battle judging. Each philosopher has a custom system prompt encoding their philosophical positions, style, and historical context. During debates, a separate judge subprocess scores your arguments on six dimensions.

- **No API key required** — authentication is handled by the Claude CLI's local OAuth
- **Concurrent subprocess pool** — up to 3 simultaneous Claude calls with automatic queuing
- **Streaming responses** — Server-Sent Events deliver philosopher replies token-by-token

## Architecture

- **Game Client**: Phaser 3 (forked from [Monster Tamer](https://github.com/devshareacademy/monster-tamer))
- **Backend**: Node.js + Express
- **AI**: Claude CLI subprocess (`claude -p`) via Max/Pro subscription
- **Transport**: SSE (Server-Sent Events) for streaming AI responses
- **Maps**: Tiled Map Editor → JSON

## Game World

8 zones + hub, each representing a philosophical domain:

1. **The Cave** (Foundations) — Plato, Kant, Hobbes, Nietzsche
2. **The Good Garden** (Virtue) — Murdoch, Anscombe, McDowell, Wolf
3. **The Emotive Fields** (Metaethics) — Ayer, Moore, Stevenson, Dewey
4. **The Wasteland** (Anti-Realism) — Mackie, Street, Wiggins
5. **The Will Factory** (Agency) — Frankfurt, Strawson, Davidson, Williams, Nagel
6. **The Trolley Tracks** (Applied Ethics) — Foot, Singer, Thomson, Langton, O'Neill, Velleman
7. **The Moral Storm** (Global Ethics) — Gardiner, Moody-Adams, Ross
8. **The Archives of Normativity** (Constructivism) — Korsgaard, Rawls, Nozick, Held
- **The Agora** (Hub) — Bentham, Mill, Dworkin

## Battle System

AI-judged philosophical debates with 7-10 exchanges per battle. Players select from 16 argument forms (Counterexample, Reductio, Socratic Questioning, Framework Shift, and more), then type their argument. A judge AI scores on 6 dimensions: logical validity, engagement, philosophical precision, rhetorical clarity, originality, and dialectical awareness.

## 9 Gym Leaders

| # | Leader | Theme |
|---|--------|-------|
| 1 | Plato | Form of the Good |
| 2 | Kant | Categorical Imperative |
| 3 | Murdoch | Moral Attention |
| 4 | Ayer | Verification Challenge |
| 5 | Mackie | Argument from Queerness |
| 6 | Frankfurt | Nested Desires |
| 7 | Foot | Double Effect |
| 8 | Gardiner | Three-Dimensional Storm |
| 9 | Korsgaard | Sources of Normativity |

## Attribution

The game client is forked from [Monster Tamer](https://github.com/devshareacademy/monster-tamer) by [DevShareAcademy](https://github.com/devshareacademy) (MIT License).

**Assets:**
- Pixel art: [Kenney](https://kenney.nl), Pimen, Parabellum Games, AxulArt, The Pixel Nook
- Music: [xDeviruchi](https://soundcloud.com/xdeviruchi)
- Sound effects: [leohpaz — RPG Essentials SFX Free](https://leohpaz.itch.io/rpg-essentials-sfx-free)

## License

[MIT](LICENSE)
