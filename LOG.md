# ETHICA Development Log

## 2026-02-10 — Sessions 1-3: Phases 1-5

### Phase 1: Project Setup (Complete)
- Forked Monster Tamer (Phaser 3) into `GitHub/ethica/`
- Downloaded all game assets (60 files from releases)
- Set up Express 5 backend in `server/`
- Created Phaser module shim (`lib/phaser.js`)
- Fixed Express 5 wildcard route (`'*'` → `'/{*splat}'`)
- Verified CLI bridge (`claude -p`) works with `proc.stdin.end()` fix

### Phase 2: Philosopher Data Layer (Complete)
- Created `philosophers.json` — 38 philosophers, 16 fields each, 7 traditions
- Wrote 38 system prompts (`server/src/prompts/philosophers/*.md`)
- Built prompt registry loading 38 .md files
- Battle judge prompt with 6-dimension scoring

### Phase 3: AI Dialogue Integration (Complete)
- CLI Bridge spawns `claude -p` subprocesses with SSE streaming
- Session manager tracks conversation history per philosopher
- `/api/dialogue` SSE endpoint for philosopher conversation
- `/api/battle/start` and `/api/battle/move` SSE endpoints
- Frontend `api-client.js` with streaming support
- Tested: Plato dialogue + Mackie battle both return substantive in-character responses

### Phase 4: World Building (Partial)
- 9 philosopher NPCs placed (7 on main map + Nietzsche in forest + Aristotle in building)
- 12 total NPC entries in npcs.json
- Updated all 9 signposts with philosophical content
- Added NPC layers to forest_1.json and building_2.json
- ETHICA title screen replaces Monster Tamer text
- Updated intro cutscene text
- **Remaining**: Custom Tiled maps for 8 philosophical zones (requires visual editor)

### Phase 5: Battle System (Complete)
- DebateScene with full state machine: INTRO → PHILOSOPHER_OPENS → PLAYER_MENU → PLAYER_INPUT → PHILOSOPHER_RESPONDS → JUDGE_EVAL → DAMAGE_ANIM → RESOLVE → FINISHED
- 4 move types: Counterexample, Reductio, Socratic Questioning, Framework Shift
- HTML textarea overlay for player argument input
- HP bars (Conviction/Resolve), exchange counter, thinking text
- Judge scoring with 6 dimensions, damage calculation with type effectiveness
- Battle engine with combo detection and signature move triggers
- Defeat tracking via dataManager.addDefeatedNpc()
- Verified in headless browser: zero JS errors, full API chain works

### Phase 6: Progression & Polish (Partial)
- Extended `data-manager.js` with ETHICA-specific state:
  - Player XP + leveling (cubic growth: level^3 * 10)
  - Philosophical Toolkit: concepts per philosopher (signature_moves as unlockable concepts)
  - Gym leader defeat tracking (9 leaders)
  - Per-philosopher debate history (wins/losses/draws/bestScore)
- Changed localStorage key from `MONSTER_TAMER_DATA` to `ETHICA_DATA`
- Wired debate-scene.js RESOLVE/FINISHED states to persist:
  - XP gains with automatic level-up detection
  - Toolkit concept unlocks (win=all 3, draw=1, loss=0)
  - Gym leader defeats
  - Debate history records
- Player level displayed in debate UI ("STUDENT (Lv.X)")
- Built Philosophical Toolkit scene (Pokedex equivalent):
  - Left panel: all 38 philosophers sorted by tradition with concept counts [n/3]
  - Right panel: philosopher detail (tradition, era, zone, debate record, key works, concepts, signature move)
  - Header: total concepts, gym leaders, level, XP
  - Scrollable list with keyboard navigation
  - Accessible from world menu (TOOLKIT replaces MONSTERS)
- Added pre-built argument templates:
  - 3 templates per move type (12 total) with fill-in-the-blank structure
  - Template buttons appear alongside textarea during PLAYER_INPUT
  - Click to populate textarea with template text, then customize
- Verified: zero JS errors in headless browser, all new features render correctly
- Built Debate Arena scene (philosopher rematch system):
  - Arena NPC (ID 13) placed in building_3 (Agora) alongside healer
  - New NPC event type: DEBATE_ARENA — launches arena scene
  - Arena shows all previously debated philosophers with W/L/D records
  - Select a philosopher to rematch — launches debate scene (no NPC defeat tracking on rematch)
  - Empty state shown when no debates completed yet
- Implemented key items system:
  - 4 philosophical key items unlocked by gym leader progress (2/4/6/8 leaders)
  - Phronesis Compass (+5% Counterexample), Genealogical Lens (+5% Framework Shift)
  - Veil of Ignorance (+5% Socratic Q.), Reflective Equilibrium (+5% Reductio)
  - Score bonuses displayed in judge commentary during debates
  - Key items shown in toolkit detail view (locked/owned status)
- Added 6 more philosopher NPCs to main map:
  - Hobbes (ID 14), Hume (ID 15), Moore (ID 16), Ayer (ID 17), Anscombe (ID 18), Williams (ID 19)
  - Total NPCs: 19 (up from 13), all with DEBATE events and defeat dialogue
  - Spread across main_1 map at varied positions
- All changes verified: 19 NPCs loaded, zero JS errors, all scenes render correctly

### Session 4: Wild Encounters, Save System, UI Polish

#### Wild Philosopher Encounters
- Replaced all monster encounters with philosopher debates
- Updated encounters.json: 3 areas with 11 unique philosophers as wild encounters
  - Area 1 (main map grass): Hobbes, Hume, Dewey, Stevenson
  - Area 2 (main map grass 2): Moore, Aristotle, Anscombe, McDowell
  - Area 3 (forest): Nietzsche, Wolf, Anscombe, Wiggins
- Modified world-scene.js encounter handler to launch DebateScene instead of BattleScene
- Wild encounters show "A wild [Name] appeared and challenges you to debate!"
- 20% encounter rate per tile step in encounter zones

#### Save System
- Added server-side save/load API endpoints (POST/GET /api/save)
- Save data persists to server/saves/ethica_save.json (JSON file on disk)
- SAVE menu option now saves to both localStorage AND server file
- EXIT menu option auto-saves to both, then returns to title screen
- loadData() falls back to server file when localStorage is empty (with data validation)

#### UI Polish
- Restored Japanese title image (モンスターテイマー) at larger scale (0.35) with "E T H I C A" subtitle
- Fixed keyboard input on title screen: Phaser keyboard.target set to window + canvas auto-focus
- Added dialogue text mask — clips text within dialogue box, auto-scrolls as content grows
- Added Pokemon-style typewriter effect for streamed philosopher speech (~55 chars/sec)
- Space key flushes typewriter buffer (skip-ahead)
- Stream timer cleanup on scene shutdown

#### Key Technical Details
- Encounter data format changed from [[monsterId, weight]] to [["philosopherId", weight]]
- Server save includes savedAt timestamp; validated on load (requires player.position and options)
- GeometryMask used for dialogue text clipping within Phaser
- Stream buffer decouples API chunk delivery from character-by-character display

### Key Technical Fixes
- `proc.stdin.end()` required for Claude CLI subprocess
- Express 5 wildcard syntax: `/{*splat}` not `*`
- Phaser CDN global re-exported via ES module shim
- Ignivolt.png case sensitivity fix

## 2026-02-10 | TerMinty-a1b2

**Work**: Completed toolkit items feature (BAG overlay with usable consumable items, server-side Claude auto-generation of philosophical arguments). Fixed critical bug where toolkit arguments were discarded (literal `[TOOLKIT]` sent to philosopher/judge instead of generated argument). Rewrote BAG overlay to match original inventory scene UI (NineSlice panels, Kenney font, cursor navigation). Fixed mouse wheel scroll speed. Fixed 4 instances of `argument` → `finalArgument` in battle.js.
**Decisions**: Used original game's NineSlice + inventory scene pattern for BAG UI rather than custom rectangles. Made toolkit items the first tab (most actionable during battle). Reduced scroll from 30px to 10px per wheel tick.
**State**: All 4 user-reported issues fixed (agree freeze, toolkit items, layout overlap, verbosity penalty). Toolkit items flow end-to-end: BAG → select item → Claude generates argument → shown to student → philosopher responds → judge scores. Server running on port 3000 with --watch, client on 8080. Ready for playtesting.
**Session**: `20260210-162515-a1b2` | Claude: `46f41b6b-7126-4d40-b4f7-205e4ecf700d`

## 2026-02-10 | TerMinty-2443

**Work**: Researched hosting Ethica on Cameron's bio GitHub Pages site (campattison.github.io/bio/). Confirmed client is pure static (no build step), bio site accepts subdirectories. Identified that debates require the Express+Claude CLI server — client alone allows world exploration but not core gameplay.
**Decisions**: No code changes. Presented 3 deployment options (static preview, full VPS deploy, hybrid).
**State**: Deployment decision pending. Key blocker: Express server needs a host with Claude CLI. Client is ~80MB (may need asset trimming for GitHub Pages). Next step: decide approach, then either deploy static preview or provision a server.
**Session**: `20260210-163651-2443` | Claude: `46f41b6b-7126-4d40-b4f7-205e4ecf700d`

## 2026-02-10 | TerMinty-46f4 (continuation)

**Work**: Added server/saves/, .claude/, .mcp.json to .gitignore before first commit. Confirmed no secrets in repo (Claude CLI authenticates via local OAuth, no API keys stored).
**Decisions**: None.
**State**: Repo ready for first commit. Deployment decision still pending (static preview vs VPS for full debates).
**Session**: continuation | Claude: `46f41b6b-7126-4d40-b4f7-205e4ecf700d`

## 2026-02-11 | TerMinty-19d1

**Work**: Implemented Quiz Goons system — 4 new files (QuizBattleScene, quiz route, recall judge prompt, quiz-content.json) and 12 modified files. Added 8 quiz goon entries to philosophers.json, reweighted encounters to 70% quiz / 15% partisan / 15% debate. QuizBattleScene supports 4 quiz modes (voice, argument, tradition, recall) with client-side MC evaluation and server-side LLM recall judging. Shortened partisan goon debates from 5 to 3 exchanges.
**Decisions**: Used Elenchus content.json directly as quiz bank (123 quotes, 38 philosophers, 7 traditions). Recall mode is the only mode hitting the server — MC modes are instant client-side. Chose to keep quiz goons out of battle-engine entirely (separate QuizBattleScene with its own damage table).
**State**: Implementation complete and server-tested. Needs in-browser E2E playtesting of all 4 quiz modes + encounter routing. No blockers.
**Session**: `20260211-131849-19d1` | Claude: `f7fa8f1b-ecf2-44a3-a479-6fa38516ad73`

## 2026-02-11 | TerMinty-5538

**Work**: Rewrote quiz-battle-scene.js to use shared BattleMenu component instead of custom ad-hoc UI, fixing 3 playtest bugs (invisible MC choices, vague reconstruct prompts, keyboard capture in textarea) as side effects.
**Decisions**: Accepted loss of green/red MC highlight and dark blue info pane aesthetic in favor of shared UI consistency. Added shutdown() for HTML cleanup.
**State**: Rewrite complete. Ready for playtest verification per the 10-point checklist in the plan.
**Session**: `20260211-191417-5538` | Claude: `a2021e3e-8c5b-45a4-99dd-a2b74194ca47`

## 2026-02-13 | TerMinty-48c3 (continued from TerMinty-6f69)

**Work**: Completed full FE-list verification of all 38 named philosophers in Ethica. Rewrote 7 critically misaligned entries (Dworkin, Langton, O'Neill, Rawls, Nozick, McDowell, Williams) and applied moderate fixes to Ross and Moody-Adams. All entries now grounded in their correct Field Exam source texts.
**Decisions**: Used 9 parallel Opus subagents for rewrites. Changed Langton's tradition to applied_ethics. Kept minor cosmetic issues (Davidson, Velleman, Nietzsche, Dewey) as optional follow-ups.
**State**: All 38 philosopher entries verified and corrected. 9 gym leaders have curated opening statements. Minor optional fixes remain. No automated test suite.
**Session**: `20260213-215959-48c3` (continuation of `20260213-104605-6f69`)

## 2026-02-15 | TerMinty-76d4

**Work**: Implemented global ESC pause menu (new scene, BaseScene hook), fixed debate text truncation (stream buffer race condition + animateText off-by-one), and improved judge feedback quality (stateful commentary with anti-repetition, specificity requirements, philosopher_reaction display).
**Decisions**: Pause menu as separate Phaser scene (not in-scene container) for reuse; opt-out pattern (`_pauseEnabled = false`) rather than opt-in; buffer-drain polling pattern matching existing PHILOSOPHER_OPENS implementation.
**State**: All changes uncommitted. Dev server starts cleanly. Needs in-game testing: ESC from world/battle/quiz scenes, debate text rendering, judge feedback variety across exchanges.
**Session**: `20260215-084902-76d4` | Claude: `1618067a-6d96-46a8-aa92-73d3bc9f401a`

## 2026-02-16 | TerMinty-6561

**Work**: Implemented debate UX overhaul — judge output overlay (scrollable HTML replacing info pane), dynamic attack menu (16 argument forms catalog + LLM suggestion + free-form option), free-form judge evaluation, and professor NPC capture ball grant with dialogue.
**Decisions**: Judge overlay reuses existing dark-blue theme; Free Form always at index 0; move suggestions are non-fatal (fallback to static menu); toolkit items still use original MOVE_TYPES.
**State**: All 3 planned changes + capture ball grant implemented. Needs playtesting. Minor follow-up: debate potion heal amount mismatch (20 vs 30), no shop system yet.
**Session**: `20260216-112259-6561` | Claude: `4402b2a8-abfa-4349-85e9-13fca9e87968`

## 2026-02-17 | TerMinty-1020

**Work**: Continued map overhaul — fixed tile GIDs, camera bounds, NPC placement, encounter system. All zones rendered distinctly. User tested and decided to revert; all changes rolled back to 75b8466.
**Decisions**: Reverted everything per user request — map generation approach needs rethinking before next attempt.
**State**: Repo clean at commit 75b8466. Map overhaul plan exists at `~/.claude/plans/indexed-enchanting-cloud.md`. Tile catalog at `/tmp/tileset-analysis/TILE_CATALOG.md` (some descriptions wrong — GID 65 is sand, 66 is green vegetation). Original PNG backups at `/tmp/original_ethica_*.png`.
**Session**: `20260217-181523-1020`

## 2026-02-20 | TerMinty-0483

**Work**: Added decline-challenge option to philosopher encounters — both wild (random) and NPC encounters now show a dialog + YES/NO confirmation menu before launching debates/quizzes.
**Decisions**: Reused existing ConfirmationMenu class for consistency; dialog-first then menu pattern matches game's interaction rhythm.
**State**: Implemented in world-scene.js. Needs browser testing to verify menu positioning and state cleanup edge cases.
**Session**: `20260220-190950-0483`

## 2026-02-21 | TerMinty-6ca1 (continuation as 6f91)

**Work**: Continued Phase 1 zone buildout. Completed cave NPC ID fix, built garden (25x25) and emotive_fields (30x25) maps via Python builder scripts. Fixed blue-sky tile misidentification through 3 rounds of pixel analysis. Registered all 9 asset keys, 9 preload calls, encounter areas 4-6, NPCs 28-31, and 3 scene transitions in main_1.json. QA passed 10/11 checks. User flagged maps as visually poor — researched pre-built map alternatives; found none exist as drop-in assets.
**Decisions**: Documented correct tile IDs in ZONE_BUILDOUT_PLAN.md (tiles 10-15 are BLUE sky, not grass). Phase 2+ approach needs rethinking — algorithmic tile placement produces flat, repetitive maps.
**State**: Phase 1 complete (cave, garden, emotive_fields all wired up). Phase 2-4 blocked on map quality strategy. User unhappy with auto-generated visual quality. Three paths: hand-craft in Tiled, AI image generation for PNGs, or improved autotiling scripts.
**Session**: `20260220-100031-6ca1` (original) → `20260221-172852-6f91` (continuation)

## 2026-02-21 | TerMinty-78e3

**Work**: Built agent-designed map system — universal assembler (`tools/assemble_map.py`), tile reference doc, and redesigned all 3 Phase 1 zones (garden 25×25, cave 25×30, emotive_fields 30×25) using Claude designer agents instead of Python random.choice() scripts. All zones assembled with correct collision, encounter, NPC, and transition data.
**Decisions**: Used floor_plan auto-tiling for cave (wall edges by adjacency) vs explicit grids for garden/emotive_fields. Kept all existing NPC IDs, encounter area IDs, and transition IDs unchanged. No game source code modified.
**State**: All 3 zones assembled and PNGs generated. Pending: in-game testing (`npm start`), Phase D zones (archives, agora) deferred until Phase 1 proven.
**Session**: `20260221-173031-78e3`

## 2026-02-22 | TerMinty-7712

**Work**: Fixed 6 Ethica debate bugs — reconstruct move crash (opening statement not reaching server), auto-scroll too fast (disabled during streaming), judge errors (CLAUDECODE nesting guard + missing fallback scores), bag inaccessible (promoted to main battle menu), toolkit items producing templates instead of LLM arguments (wired to [TOOLKIT] server path), and ramble damage removed entirely.
**Decisions**: Replaced AGREE with BAG in the 2x2 battle menu grid rather than adding a 5th option (avoids invasive BattleMenu refactor). AGREE moved to bag tab 5 where it already existed. Ramble damage fully removed rather than tuned — Cameron confirmed it doesn't work as intended.
**State**: All fixes applied to working tree, server restarted and tested. Pending: git commit of all changes.
**Session**: `20260222-104848-7712`

## 2026-02-23 | TerMinty-7473

**Work**: Fixed judge and toolkit failures — diagnosed CLAUDECODE nesting guard (uncommitted fix from 7712) and Opus timeout as dual root causes. Made model configurable per CLI call: philosopher stays Opus, judge/toolkit/suggestions switched to Sonnet. Increased timeouts to 60-90s to handle rate limit contention with active Claude Code sessions. Added error visibility to fallback commentary.
**Decisions**: Sonnet for utility calls (judge scoring, toolkit generation, move suggestions) — sufficient quality, 3-5x faster. Generous timeouts for rate limit contention.
**State**: Judge and toolkit working end-to-end. All changes uncommitted. Rate limit contention with concurrent CC sessions remains an architectural limitation.
**Session**: `20260223-185509-7473`
