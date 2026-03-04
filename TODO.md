# ETHICA: Remaining Work

## Phase 4: World Building (Remaining)
- [x] Build Phase 1 zone maps: Cave (25x30), Garden (25x25), Emotive Fields (30x25)
- [x] Register Phase 1 assets (9 keys in asset-keys.js, 9 preload calls, encounter areas 4-6)
- [x] Add NPCs 28-31 (McDowell, Wolf, Dewey, Stevenson) to npcs.json
- [x] Add scene transitions in main_1.json for cave, garden, emotive_fields
- [x] **RESOLVED**: Improve map visual quality — agent-designed map system replaces Python autobuilder. Universal assembler + Claude designer agents produce coherent, beautiful maps. All 3 Phase 1 zones redesigned.
- [ ] Build Phase 2 zone maps: Archives, Agora
- [ ] Build Phase 3 zone maps: Will Factory, Trolley Tracks, Wasteland, Moral Storm
- [ ] Create 7 route maps connecting zones
- [ ] Place remaining ~18 philosophers as NPCs across future zone maps
- [ ] Implement wandering philosopher spawn logic on routes
- [ ] Add zone-specific mechanics (hidden paths in Garden, control inversion in Factory)
- [ ] Battle backgrounds for each zone (currently only forest-background.png exists)

## Phase 5.5: UX & Quality Fixes
- [x] Global ESC pause menu (save/resume/exit from any scene)
- [x] Fix debate text truncation (stream buffer race condition in PHILOSOPHER_RESPONDS)
- [x] Fix animateText off-by-one (callback fired before last character)
- [x] Improve judge feedback quality (stateful commentary, anti-repetition, specificity requirements)
- [x] Display philosopher_reaction in judge results
- [x] Judge output overlay (scrollable HTML overlay replacing 2-line info pane)
- [x] Dynamic attack menu (16-form catalog, LLM-suggested, Free Form option)
- [x] Free-form judge evaluation (no move-type penalty)
- [x] Professor NPC gives capture balls + explains capture mechanic
- [ ] Fix debate potion heal amount mismatch (uses 20 instead of 30 — effect is string not object)
- [ ] E2E test: ESC pause from world, battle, quiz scenes
- [ ] E2E test: judge feedback variety across multi-exchange debates
- [ ] E2E test: judge overlay display, dynamic menu cycling, free-form evaluation
- [ ] E2E test: philosopher capture + deploy as ally

## Phase 6: Progression & Polish (Remaining)
- [x] XP/leveling system for player (cubic growth, auto level-up)
- [x] Philosophical Toolkit scene (Pokedex — concepts collected per philosopher)
- [x] Gym leader progression tracking (9 gym leaders)
- [x] Save/load with ETHICA-specific data (XP, toolkit, gym leaders, debate history)
- [x] Pre-built argument templates for accessibility (3 per move type)
- [x] Debate history per philosopher (wins/losses/draws/bestScore)
- [x] Key items system (4 items unlocked by gym leader progress)
- [x] Debate Arena in Agora (rematch defeated philosophers)
- [x] Pokemon-style battle UI (sprites, HealthBars, 2x2 menu, bottom panel)
- [x] Agree move (store beliefs, end debate peacefully)
- [x] Belief tracking system (persisted, viewable in BAG)
- [x] Consumable toolkit items (auto-generated arguments via Claude)
- [x] BAG overlay with NineSlice panels (Toolkit/Beliefs/Key Items tabs)
- [x] Verbosity penalty (long philosopher speeches cost conviction HP)
- [x] npcFrame field for philosopher battle sprites
- [x] Quiz Goons — 4-mode trivia encounters (voice/argument/tradition/recall), 70% of random encounters
- [x] Partisan goon debates shortened to 3 exchanges (was 5)
- [ ] Background music and sound effects
- [x] Rewrite quiz-battle-scene.js to use shared BattleMenu component (was custom ad-hoc UI)
- [ ] E2E playtest all 4 quiz modes in browser (post-BattleMenu rewrite)

## Phase 7: Testing & Launch
- [ ] Full playthrough: Cave → Garden → Fields → Wasteland → Factory → Tracks → Storm → Archives
- [ ] Test all 9 gym leader battles
- [ ] Test all NPC interactions and quests
- [ ] Test save/load persistence
- [ ] Performance test AI response times (target < 5s to first token)
- [ ] Deploy to GitHub Pages or itch.io
- [ ] Deploy client to bio site (campattison.github.io/bio/ethica/) — static preview possible now
- [ ] Provision server host (VPS/Railway/Fly.io) with Claude CLI for full deployment
- [ ] Trim client assets (~80MB, heavy for GitHub Pages)
- [ ] Update ETHICA_API_BASE in main.js for production server URL

## Current Stats
- Philosophers with prompts: 38/38
- Philosophers in toolkit: 38/38 (all browsable)
- Philosophers as NPCs: 15 debatable + 4 non-combat + 4 new zone NPCs (23 total NPC entries 1-31)
  - Main map: Plato, Kant, Murdoch, Mackie, Singer, Frankfurt, Korsgaard + Hobbes, Hume, Moore, Ayer, Anscombe, Williams
  - Forest: Nietzsche
  - Building 2: Aristotle (healer)
  - Building 3: Agora healer + Debate Arena NPC
  - Cave: Hobbes(14), Plato(3), Kant(4), Nietzsche(11)
  - Garden: Anscombe(18), Murdoch(5), McDowell(28), Wolf(29)
  - Emotive Fields: Moore(16), Ayer(17), Stevenson(31), Dewey(30)
- Maps with NPC layers: 8/8 (main_1, building_1/2/3, forest_1, cave, garden, emotive_fields)
- Signs updated: 9/9
- Wild encounter areas: 6 (areas 1-3 main/forest, 4=cave, 5=garden, 6=emotive_fields)
- Quiz goons: 8 (2 per mode × 2 difficulty tiers) using 123-quote Elenchus bank
- Save system: localStorage + server/saves/ethica_save.json
- Battle system: Pokemon-style UI with sprites, agree move, toolkit items, verbosity penalty, 5-turn battles (3 for goons)
- Toolkit concepts: 114 total (3 signature moves × 38 philosophers)
- Argument forms catalog: 16 (dynamic suggestion per round)
- Argument templates: 12 static (3 per original move type) + dynamic per form
- Key items: 4 (unlocked at 2/4/6/8 gym leaders)
- Storage key: ETHICA_DATA (localStorage)
