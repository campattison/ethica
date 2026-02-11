# ETHICA: Remaining Work

## Phase 4: World Building (Remaining)
- [ ] Design tilesets for 8 philosophical zones in Tiled Map Editor
- [ ] Create zone maps: Cave, Garden, Fields, Wasteland, Factory, Agora, Tracks, Storm, Archives
- [ ] Create 7 route maps connecting zones
- [ ] Place remaining ~22 philosophers as NPCs across future zone maps
- [ ] Implement wandering philosopher spawn logic on routes
- [ ] Add zone-specific mechanics (hidden paths in Garden, control inversion in Factory)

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
- [ ] Background music and sound effects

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
- Wild encounter areas: 3 (11 unique philosophers across areas)
- Save system: localStorage + server/saves/ethica_save.json
- Battle system: Pokemon-style UI with sprites, agree move, toolkit items, verbosity penalty, 5-turn battles
- Toolkit concepts: 114 total (3 signature moves × 38 philosophers)
- Argument templates: 12 (3 per move type)
- Key items: 4 (unlocked at 2/4/6/8 gym leaders)
- Storage key: ETHICA_DATA (localStorage)
