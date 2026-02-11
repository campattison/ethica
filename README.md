# ETHICA: A Philosophical RPG

A browser-based Pokemon-style RPG where 38 philosophers from a graduate ethics field exam are AI-backed NPCs. Players explore an abstract philosophical landscape, converse with philosophers, and engage in AI-judged philosophical debate battles.

## Architecture

- **Game Client**: Phaser 3 (forked from Monster Tamer)
- **Backend**: Node.js + Express
- **AI**: Claude CLI subprocess (`claude -p`) via Max subscription — zero marginal cost
- **Transport**: SSE (Server-Sent Events) for streaming AI responses
- **Maps**: Tiled Map Editor → JSON

## Quick Start

```bash
# Start the backend server
cd server
npm install
npm start

# The server serves the client at http://localhost:3000
```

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

AI-judged philosophical debates with 7-10 exchanges per battle. Players select a move type (Counterexample, Reductio, Socratic Questioning, Framework Shift), then type their argument. A judge AI scores on 6 dimensions: logical validity, engagement, philosophical precision, rhetorical clarity, originality, and dialectical awareness.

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
