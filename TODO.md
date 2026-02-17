# ETHICA: Remaining Work

## Phase 4: World Building (Remaining)
- [ ] Design tilesets for 8 philosophical zones in Tiled Map Editor
- [ ] Create zone maps: Cave, Garden, Fields, Wasteland, Factory, Agora, Tracks, Storm, Archives
- [ ] Create 7 route maps connecting zones
- [ ] Place remaining ~22 philosophers as NPCs across future zone maps
- [ ] Implement wandering philosopher spawn logic on routes
- [ ] Add zone-specific mechanics (hidden paths in Garden, control inversion in Factory)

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
- Philosophers as NPCs: 15 debatable + 4 non-combat (19 total NPC entries)
  - Main map: Plato, Kant, Murdoch, Mackie, Singer, Frankfurt, Korsgaard + Hobbes, Hume, Moore, Ayer, Anscombe, Williams
  - Forest: Nietzsche
  - Building 2: Aristotle (healer)
  - Building 3: Agora healer + Debate Arena NPC
- Maps with NPC layers: 5/5 (main_1, building_1, building_2, building_3, forest_1)
- Signs updated: 9/9
- Wild encounter areas: 3 (reweighted: 70% quiz goons, 15% partisan goons, 15% philosopher debates)
- Quiz goons: 8 (2 per mode × 2 difficulty tiers) using 123-quote Elenchus bank
- Save system: localStorage + server/saves/ethica_save.json
- Battle system: Pokemon-style UI with sprites, agree move, toolkit items, verbosity penalty, 5-turn battles (3 for goons)
- Toolkit concepts: 114 total (3 signature moves × 38 philosophers)
- Argument forms catalog: 16 (dynamic suggestion per round)
- Argument templates: 12 static (3 per original move type) + dynamic per form
- Key items: 4 (unlocked at 2/4/6/8 gym leaders)
- Storage key: ETHICA_DATA (localStorage)
