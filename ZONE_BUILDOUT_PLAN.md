# Ethica Zone Buildout Plan

**Editor**: TerMinty-6ca1 (session 20260220-100031-6ca1)
**Status**: ACTIVE — orchestrating full map expansion
**Role**: Editor-in-chief overseeing parallel agent buildout of 10 new game zones

---

## Editor's Mandate

Cameron has appointed the current agent as **editor** for this large buildout. The editor:
- Oversees the operation through completion
- Sends out verification teams, quality control teams
- Exacts the highest standard from workers
- Ensures tiles are used in clever but honest ways (cave tile = cave, water tile = water)
- May generate new tile images when existing assets are insufficient
- Never stretches conceivability — if a tile says cave, it's a cave

---

## Critical Architecture Understanding

**This game uses PRE-RENDERED PNG map images, NOT runtime tile assembly.**

Each zone requires:
1. **Tiled JSON** (.json) — collision, encounter zones, NPC placements, scene transitions, camera bounds
2. **Background PNG** — the actual visual map layer (rendered from Tiled or hand-painted)
3. **Foreground PNG** — overlay layer (tree canopies, rooftops that render above player)
4. **Asset key constants** in `client/src/assets/asset-keys.js`
5. **Loading code** in `client/src/scenes/preload-scene.js`
6. **World scene integration** — `world-scene.js` handles dynamic map loading via `area` name

The visual PNGs are what the player sees. The JSON is for game logic (collision, encounters, NPCs). Phaser loads the JSON for data, then displays the PNGs as plain images.

**Tile size**: 64x64 pixels (defined in `client/src/config.js`)

---

## Existing Assets (379 tiles across 11 tilesets)

| Tileset | Tiles | Content |
|:---|:---|:---|
| BasicPlains-Ver.2 (AxulArt) | 64 | Grass, paths, trees, fences, flowers, stones |
| Beach-and-caves (AxulArt) | 120 | Sand, water, cave walls/floor, rocks, boulders, mountains |
| Basic-Top-down-interior (AxulArt) | 120 | Furniture, floors, walls, doors, interior decor |
| house2 (Pixel Nook) | 12 | Blue-roofed house exterior |
| shop_fixed | 49 | Shop/store building exterior |
| grass/bushes/collision/encounter/entrance | 14 | Utility tiles |

**Existing maps**: main_1 (40x87 tiles), forest_1 (20x12), building_1/2/3 (13x9 each)

---

## Zone Buildout Plan (10 zones, ordered by tile readiness)

### Phase 1: Zones buildable with existing + minor new tiles

| Zone | Size Target | Philosophers | Tile Strategy |
|:---|:---|:---|:---|
| **cave** | ~25x30 | Plato (gym), Kant (gym), Hobbes (gate), Nietzsche (secret) | Beach-and-caves tileset has cave walls/floor/rocks. Generate: torches, shadow imagery, deeper cave variants |
| **garden** | ~25x25 | Anscombe (gatekeeper), Murdoch (gym), McDowell, Wolf | BasicPlains grass/flowers/trees/fences. Generate: flower beds, benches, fountains, trellises, garden paths |
| **emotive_fields** | ~30x25 | Moore, Dewey (border), Ayer (gym), Stevenson | BasicPlains grass base. Generate: palette-swapped colored ground variants, mist/glow overlays |

### Phase 2: Zones needing moderate new tiles

| Zone | Size Target | Philosophers | Tile Strategy |
|:---|:---|:---|:---|
| **archives** | ~25x30 | Rawls, Nozick, Korsgaard (gym), Held | Interior tileset base (bookshelves, tables). Generate: large wall bookshelves, marble floor, columns, scroll racks |
| **agora** | ~30x30 | Bentham (shop), Mill (shop), Dworkin (optional boss) | Generate: Greek columns, marble floors, market stalls, amphitheater seating, statues |

### Phase 3: Zones needing significant new tiles

| Zone | Size Target | Philosophers | Tile Strategy |
|:---|:---|:---|:---|
| **will_factory** | ~25x30 | Strawson, Davidson, Williams, Frankfurt (gym), Nagel | Generate: gears, pipes, conveyor belts, metal floors, steam vents, control panels |
| **trolley_tracks** | ~35x20 | Foot (gym), Singer, Langton, O'Neill, Thomson, Velleman | Generate: rail tracks, switches, platforms, signals, track-side scenery |
| **wasteland** | ~25x20 | Mackie (gym), Wiggins, Street | Generate: cracked earth, dead trees, ruins, ash, grey/brown desolate terrain |
| **moral_storm** | ~25x25 | Ross, Moody-Adams, Gardiner (gym) | Generate: dark terrain, storm-damaged structures, churning dark water, wind-swept elements |

### Phase 4: Integration

| Task | Details |
|:---|:---|
| **wandering** (Aristotle, Hume) | Already in encounter tables. May add roaming NPC logic across zones. No dedicated map needed. |
| **Scene transitions** | Connect all zones to main_1 or to each other. Update main_1 with new exits. |
| **Encounter tables** | Each zone needs encounter area definitions with weighted philosopher spawns |
| **Battle backgrounds** | Each zone needs a battle background PNG (currently only forest-background.png exists) |

---

## Per-Zone Deliverables Checklist

For EACH zone, a worker must produce:

- [ ] Tileset sprites (64x64, consistent pixel art style)
- [ ] Background PNG (pre-rendered map visual)
- [ ] Foreground PNG (overlay layer)
- [ ] Tiled JSON with layers: Ground, Collision, Encounter, Foreground, NPC placements, Scene-Transitions, Camera-Bounds, Area-Metadata
- [ ] Battle background PNG (1024x576, painted style matching forest-background.png)
- [ ] Asset key constants added to asset-keys.js
- [ ] Loading code added to preload-scene.js
- [ ] Scene transition objects connecting to adjacent zones
- [ ] Encounter area definitions with philosopher spawn weights
- [ ] NPC placement coordinates for all zone philosophers

---

## Quality Standards

1. **Tile honesty**: Cave tile = cave. Water tile = water. Never repurpose tiles beyond recognition.
2. **Style consistency**: All new pixel art must match the AxulArt 64x64 aesthetic (clean lines, muted palette with accent colors, top-down perspective)
3. **Collision accuracy**: Every wall, water edge, and obstacle must have collision tiles
4. **Playable paths**: Clear navigable routes through each zone. No dead ends without purpose.
5. **Encounter balance**: Grass/encounter areas sized proportionally to zone philosopher count
6. **NPC placement**: Philosophers positioned in thematically appropriate locations within their zone
7. **Camera bounds**: Properly defined for each zone area
8. **Scene transitions**: Bidirectional — if you can go A→B, you can go B→A

---

## Verification Protocol

After each zone is built:
1. **Asset verification agent**: Confirms all files exist, correct dimensions, valid JSON
2. **Collision QA agent**: Walks every tile checking collision logic, no stuck spots
3. **Integration test agent**: Verifies scene transitions work, encounter tables load, NPCs spawn correctly
4. **Visual QA agent**: Reviews map aesthetics, tile usage, style consistency

---

## Current Progress

- [x] Bug fixes committed (judge, bag, toolkit, opening statements)
- [x] Phase 1 zones (cave, garden, emotive_fields) — ALL COMPLETE + QA PASSED
  - [x] Cave: 25x30, dark rock walls + stone floors, 4 NPCs (Hobbes=14, Plato=3, Kant=4, Nietzsche=11), encounter area 4
  - [x] Garden: 25x25, tree border + stone paths + flowers + water, 4 NPCs (Anscombe=18, Murdoch=5, McDowell=28, Wolf=29), encounter area 5
  - [x] Emotive Fields: 30x25, four mood quadrants (beige/green), 4 NPCs (Moore=16, Ayer=17, Stevenson=31, Dewey=30), encounter area 6
  - [x] All 9 asset keys registered in asset-keys.js
  - [x] All 9 loading calls in preload-scene.js
  - [x] Encounter areas 4, 5, 6 added to encounters.json
  - [x] NPC entries 28-31 (McDowell, Wolf, Dewey, Stevenson) added to npcs.json
  - [x] Scene transitions in main_1.json: cave(x=384,y=1664), garden(x=1920,y=3200), emotive_fields(x=2432,y=3840)
  - [x] QA: 10/11 checks PASS (collision density "fail" is by design — open zones have less wall)
- [ ] Phase 2 zones (archives, agora)
- [ ] Phase 3 zones (will_factory, trolley_tracks, wasteland, moral_storm)
- [ ] Phase 4 integration (transitions, encounters, battle backgrounds, wanderers)
- [ ] Full QA pass

---

## Tileset Knowledge (CRITICAL — learned through painful iteration)

**BasicPlains-ALL** (23 cols x 9 rows = 207 tiles at 16px, scaled 4x to 64px):
- **Confirmed GREEN grass**: [8, 9, 42, 77, 78, 79, 134] (tiles 10-15 are BLUE sky, NOT light grass!)
- **Stone path** (purple-gray): [30, 31, 32, 93, 94, 95, 116, 117, 118]
- **Green flowers** (daisies on grass): [155, 156, 177, 178, 179]
- **Beige flowers** (daisies on sand): [153, 154]
- **Beige/sand** (warm variation): [110, 131, 132, 133]
- **Trees/canopy**: [4, 18, 83] (large), [2, 3, 24, 25, 26] (bushes)
- **Fence**: [1] (posts)
- **Boulder**: [5, 46]
- **Water**: [73] (deep navy), [74] (edge with white)
- **Wooden planks**: [100, 101, 119, 120]

**Beach-and-caves-ALL** (15 cols x 24 rows = 360 tiles at 16px):
- **Cave floor** (light stone): [93, 94, 95, 78, 79, 90, 91]
- **Wall edges**: top=[75, 76], bottom=[45, 46], left=[60, 61], right=[62, 63]
- **Water**: [21, 22, 23]
- **Rocks**: [3, 33, 107]
- **Plants**: [35, 52]
- **Wall strategy**: Use WALL_FILL_SENTINEL=-1 (no tile, dark bg shows as rock)

**Interior** (already in repo as `axulart/beach/crushed.png`, 12x10=120 tiles at 64px):
- Furniture, beds, shelves, walls, doors — for archives and building interiors

**Source tilesets secured**: `client/assets/images/tilesets/sources/` (both ALL versions + licenses)

---

## Builder Script Pattern

Each zone uses a Python builder script in `tools/`:
- `build_cave.py` — Beach-and-caves tileset, dark bg + floor tiles
- `build_garden.py` — BasicPlains tileset, green grass bg
- `build_emotive_fields.py` — BasicPlains tileset, green/beige variation

Pattern: boolean/cell-type grid → tile selection → PNG rendering → Tiled JSON generation.
All scripts use `from __future__ import annotations` and PIL/Pillow.
Source tilesets are at `sources/` dir (16px), scaled 4x with NEAREST to 64px.

---

## Key File Paths

| File | Purpose |
|:---|:---|
| `client/assets/data/philosophers.json` | All 54 philosophers with zone assignments |
| `client/assets/data/main_1.json` | Main overworld tilemap (40x87, nextobjectid=75) |
| `client/assets/data/encounters.json` | Encounter areas 1-6 defined |
| `client/assets/data/npcs.json` | NPC entries 1-31 defined |
| `client/assets/data/items.json` | Item definitions |
| `client/src/assets/asset-keys.js` | Asset key constants (WORLD_ASSET_KEYS has all Phase 1) |
| `client/src/scenes/preload-scene.js` | Asset loading (all Phase 1 zones loaded) |
| `client/src/scenes/world-scene.js` | World/map rendering and transitions (data-driven, no code changes needed) |
| `client/src/scenes/debate-scene.js` | Debate battle scene |
| `client/src/config.js` | TILE_SIZE = 64 |
| `client/assets/images/monster-tamer/map/` | Map PNGs (cave, garden, emotive_fields added) |
| `client/assets/images/tilesets/sources/` | Source tilesets (BasicPlains-ALL, Beach-and-caves-ALL) |
| `client/assets/images/tilesets/` | Scaled 64px tilesets (basicplains_64.png, beach_caves_64.png) |
| `tools/` | Builder scripts + tile catalogs |
