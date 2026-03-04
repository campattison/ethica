# Tile Reference — BasicPlains-ALL

Tileset: `BasicPlains-ALL.png` — 23 columns × 9 rows = 207 tiles (indices 0–206).
Source: 16×16px per tile. Rendered at 64×64px (4× nearest-neighbor).

Reference image: `tools/basicplains_fullscale_catalog.png` (each tile labeled with its index).

---

## Tile Index Map

### Row 0 (0–22)

| Index | Description | Collision | Notes |
|-------|-------------|-----------|-------|
| 0 | Empty/dark background | — | Transparent; shows background fill color |
| 1 | White fence posts (double) | YES | Two vertical fence posts |
| 2 | Small round bush | YES | Bright green, compact |
| 3 | Medium round bush | YES | Slightly larger than 2 |
| 4 | **Large tree canopy** | YES (bg) / NO (fg) | Fills entire tile. USE IN FOREGROUND for player-walks-behind effect. Use tile 29 (trunk) in background at same position. |
| 5 | Dark boulder / cave mouth | YES | Very dark; looks like a void on bright grass. Use sparingly. |
| 6 | Empty/dark | — | Unused |
| 7 | Grass — dark green, prominent blades | NO | Good for shaded/forest-adjacent areas |
| **8** | **Grass — PRIMARY** | NO | Medium green, subtle texture. Use for 80%+ of grass surfaces. |
| 9 | Grass — lighter green | NO | Good as sparse variation mixed with 8 |
| 10–22 | **SKY tiles** — NOT grass | — | Blue/teal backgrounds, cloud fragments, grass-edge-on-sky. DO NOT use as ground tiles! |

### Row 1 (23–45)

| Index | Description | Collision | Notes |
|-------|-------------|-----------|-------|
| 23 | Small flower on grass | NO | Single pink/white flower |
| 24 | Small bush on grass | YES | Dark green bush, compact |
| 25 | Medium round bush on grass | YES | Green, round shape |
| 26 | Medium bush on grass | YES | Slightly different shape than 25 |
| 27 | Tree canopy (partial right) | YES | Half-canopy, for border edges |
| 28 | Small full tree on grass | YES | Complete tree in one tile — trunk + canopy combined |
| 29 | **Tree trunk** (bare post) | YES | Use with tile 4 (canopy) in foreground layer above |
| 30 | Stone path — cobblestone | NO | Purple-gray cobblestone, textured |
| 31 | Stone path — cobblestone | NO | Similar to 30, slight variation |
| 32 | Stone path — cobblestone | NO | Similar to 30–31 |
| 33 | Fence post on stone path | YES | Vertical post on path surface |
| 34–36 | Light grass variations | NO | Slightly different green tones |
| 37 | Tree canopy on medium grass | YES | Large green canopy, dark grass below |
| 38–39 | Grass variations | NO | Medium-light green |
| 40 | Medium tree on grass | YES | Full tree, medium size |
| 41 | Dark green grass | NO | Deeper green than 8 |
| 42 | Grass variation | NO | Medium green, different texture |
| 43–45 | Sky/water transitions | — | Not ground tiles |

### Row 2 (46–68)

| Index | Description | Collision | Notes |
|-------|-------------|-----------|-------|
| 46 | Dark rock/boulder | YES | Large dark stone, similar to 5 |
| 47–49 | Green grass variations | NO | Different shades |
| 50 | Light beige patch | NO | Sand/dirt, for terrain transitions |
| 51 | Round rock on beige | YES | Small boulder on sand |
| 52 | Small object (unclear) | — | Rarely used |
| 53–54 | Stone path continuation | NO | Part of path set |
| 55 | Fence posts on stone path | YES | Multiple posts on path |
| 56 | Tree trunk on path | YES | Trunk growing through path |
| 57–60 | Grass/tree mixed tiles | Varies | Transition tiles |
| 61–63 | Tree/canopy pieces | YES | Parts of multi-tile tree compositions |
| 64–65 | Trees on grass | YES | Full trees |
| 66–68 | Fence/grass border | YES | Fence along grass edge |

### Row 3 (69–91)

| Index | Description | Collision | Notes |
|-------|-------------|-----------|-------|
| 69–72 | Light green/yellow grass | NO | Warm-toned grass, good for sunny areas |
| **73** | **Deep water** (dark blue) | YES | Interior of water bodies. Never at edges. |
| **74** | **Water edge** (frothy) | YES | White froth/ripple. Place where water meets land. Orient correctly relative to water body. |
| 75 | Dark water-related tile | YES | Deep/shadow water |
| 76 | Grass — medium green | NO | Good subtle variation |
| **77** | **Grass — light variation** | NO | Excellent sparse variation with 8. Use ~10% mix. |
| 78 | Grass — very light | NO | Even lighter than 77 |
| **79** | **Grass — detail accent** | NO | Grass with tiny highlight. Good ~5% accent. |
| 80–81 | Large green bush/hedge | YES | Wide bushy hedges |
| 82–83 | Large tree canopy variations | YES | Big round canopies. Foreground candidates. |
| 84–87 | Mixed transition tiles | Varies | Grass/path/tree boundaries |
| 88–89 | Fence/sign on grass | YES | Decorative objects |
| 90–91 | Water/sky tiles | — | Not ground tiles |

### Row 4 (92–114)

| Index | Description | Collision | Notes |
|-------|-------------|-----------|-------|
| 92 | Dark interior (doorway) | YES | Building entrance |
| **93** | **Stone path — clean base** | NO | Cleaner than 30–32. Good primary path tile. |
| 94 | Stone path variation | NO | Slight texture difference from 93 |
| 95 | Stone path variation | NO | Another path variation |
| 96 | Wood boardwalk (horizontal) | NO | Plank flooring |
| 97 | Solid blue (water) | YES | Water fill |
| 98 | Empty | — | Unused |
| 99–101 | Wood boardwalk variations | NO | Different plank patterns |
| 102–103 | Empty/white | — | Unused |
| 104 | Small object on path | — | Rarely used |
| 105–106 | Large green bush/tree | YES | Dense vegetation |
| 107 | Mixed tile | — | Transition |
| 108–109 | Dark objects (cave mouth) | YES | Dark holes/entrances |
| **110** | **Beige/sand patch** | NO | Good for terrain transitions to warm areas |
| 111–114 | Water/sky transitions | — | Not ground tiles |

### Row 5 (115–137)

| Index | Description | Collision | Notes |
|-------|-------------|-----------|-------|
| 115–121 | Stone/wood path edges | NO | Path edge and border tiles |
| 122–124 | Wood boardwalk | NO | Horizontal planks |
| 125–126 | Empty/white | — | Unused |
| 127 | Sign/post | YES | Small sign |
| 128 | Tree/bush | YES | Dense green |
| 129 | Dark plant | YES | Cave-like plant |
| 130 | Medium tree | YES | Full tree |
| **131** | **Beige grass — light** | NO | Sand/warm grass, good for Wolf's zone |
| **132** | **Beige grass — medium** | NO | Warm grass variation |
| **133** | **Beige grass — textured** | NO | Beige with visible grass texture |
| **134** | Green grass variation | NO | Another green grass for variety |
| 135–137 | Water/edge tiles | — | Water boundary tiles |

### Row 6 (138–160)

| Index | Description | Collision | Notes |
|-------|-------------|-----------|-------|
| 138–144 | Path/stone variations | NO | Additional path textures |
| 145–148 | Blue water | YES | Water fill tiles |
| 149 | Round rock | YES | Stone on water/ground |
| 150–151 | Blue water | YES | More water fill |
| 152 | Plant/vine | YES | Green vegetation |
| **153** | **Beige ground + flowers** | NO | Warm ground with white flowers. Good for themed areas. |
| **154** | **Beige ground + flowers** | NO | Variation of 153 |
| **155** | **Green grass + white flowers** | NO | Daisies on green grass. Excellent for flower clusters. |
| **156** | **Green grass + white flowers** | NO | Variation of 155 |
| 157–160 | Water/path transitions | — | Edge tiles |

### Row 7 (161–183)

| Index | Description | Collision | Notes |
|-------|-------------|-----------|-------|
| 161–172 | Blue water/empty | YES/— | Water fill and empty tiles |
| 173–174 | Wood plank borders | NO | Edge of boardwalk |
| 175–176 | Empty | — | Unused |
| **177** | **Grass + daisies cluster** | NO | Multiple white flowers on green. Great for flower patches. |
| **178** | **Grass + daisy** | NO | Single flower on green |
| **179** | **Grass + daisy** | NO | Another flower variation |
| 180–183 | Beige/sand + flowers + water edges | NO/YES | Mixed transition tiles |

### Row 8 (184–206)

| Index | Description | Collision | Notes |
|-------|-------------|-----------|-------|
| 184–192 | Blue water/empty | YES/— | Water and empty tiles |
| 193 | Round rock on water | YES | Boulder in water |
| 194–197 | Blue water | YES | Water fill |
| 198 | Empty | — | Unused |
| 199–202 | Water edge/beach transitions | — | Water-sand boundary |
| 203–206 | Blue water/sky | — | Deep water and sky |

---

## Tile Groups — What Goes Together

### Grass Surfaces
- **Primary**: Tile 8 (80% coverage)
- **Variation**: 77 (10%), 79 (5%), 9 (5%)
- **AVOID**: Using all 7+ grass tiles equally (creates checkerboard)

### Trees (Multi-Tile Composition)
Background layer:
- **Trunk**: Tile 29 (collision=YES) — place where the tree "stands"

Foreground layer (player walks behind):
- **Canopy**: Tile 4 — place at same position as trunk, or one row ABOVE trunk
- **Alt canopy**: 82, 83 — larger/different canopy shapes

Single-tile trees (simpler, all-in-one):
- Tile 28 (small tree), 40 (medium tree), 64 (tree on grass)
- These go in background only. Player cannot walk behind them.

### Stone Paths
- **Primary body**: Tile 93 (cleanest). Use for 80%+ of path.
- **Variation**: 94, 95 (subtle texture changes)
- **Alt style**: 30, 31, 32 (more textured cobblestone)
- Use ONE primary tile for consistency, variations only at 10-20% mix

### Wood Boardwalk
- **Body**: 96, 99, 100, 101 (horizontal planks)
- **Edges**: 122, 123, 124 (boundary pieces)
- **End caps**: 173, 174

### Water Feature
- **Deep water**: 73 (dark blue, INTERIOR only)
- **Edge/froth**: 74 (white ripple, PERIMETER)
- **Rule**: Deep water (73) must be surrounded by edge tiles (74) on all land-facing sides
- Collision: YES for all water tiles

### Flowers
Place in **intentional clusters** of 3–5 tiles, NOT scattered individually.

Green grass flowers:
- 155, 156 (flowers on green grass)
- 177, 178, 179 (daisies on green grass)

Beige/warm flowers:
- 153, 154 (flowers on beige ground)

### Bushes
- Small: 2, 3, 24
- Medium: 25, 26
- Large hedge: 80, 81
- All have collision=YES

### Fences
- 1 (double fence post)
- 33 (fence on path)
- 55 (fences on path)
- 66–68 (fence border pieces)

### Beige/Sand Ground
- **Primary**: 131 (80% of beige areas)
- **Variation**: 132, 133
- **Transition**: 110, 50 (single beige patches for grass→sand edge)

---

## Collision Lookup

Tiles that block player movement (collision=YES):

```
1, 2, 3, 4, 5,
24, 25, 26, 27, 28, 29, 33,
37, 40, 46, 51, 55, 56,
61, 62, 63, 64, 65, 66, 67, 68,
73, 74, 75, 80, 81, 82, 83,
88, 89, 92, 105, 106, 108, 109,
127, 128, 129, 130, 149, 152
```

Everything else is walkable (collision=NO).

---

## Design Principles

1. **One primary tile per surface.** Grass = 80% tile 8. Path = 80% tile 93. Beige = 80% tile 131. Variation tiles at 10-20%.

2. **Trees as groups.** Trunk (29) in background with collision. Canopy (4) in foreground one row above. Border trees should be consistent rows, not random mix.

3. **Flower clusters, not confetti.** Group 3-5 flower tiles together. Don't scatter single flowers.

4. **No dark-on-light.** Tile 5 on bright grass looks like a void. Avoid.

5. **Water body = deep center + frothy edge.** Tile 73 inside, tile 74 on all land-facing edges.

6. **Terrain transitions.** Where beige meets green, use flower tiles (153-156) or single transition tiles (110, 50) as a strip.

7. **Path consistency.** Don't mix 30-32 and 93-95 styles in the same path. Pick one family.

---

## Known Gotchas

- **Tiles 10–22 are SKY, not grass.** They have blue/teal backgrounds. Never use on ground.
- **Tile 0 is transparent.** Shows whatever background_color is set to.
- **Tile 4 (canopy) blocks movement in background.** Put it in foreground layer for walk-behind.
- **Tile 29 (trunk) has no canopy.** Always pair with tile 4 in foreground above it.
- **Random tile selection creates checkerboard.** The #1 cause of visual noise. Pick ONE primary tile per surface type.

---

# Tile Reference — Beach-and-caves-ALL

Tileset: `Beach-and-caves-ALL.png` — 15 columns × 24 rows = 360 tiles (indices 0–359).
Reference image: `tools/cave_tile_catalog.png`.

## Key Cave Tiles

### Floor
- **Primary**: 93 (stone floor base) — use for 80%+
- **Variation**: 94, 95 (subtle floor texture)
- Additional: 78, 79, 90, 91

### Walls
Auto-tile by adjacency — pick wall edge tiles based on which neighbors are floor:
- **Top edge**: 75, 76 (ceiling meets floor)
- **Bottom edge**: 45, 46 (floor meets wall below)
- **Left edge**: 60, 61
- **Right edge**: 62, 63
- **Corners**: TL=75, TR=76, BL=45, BR=46
- **Wall fill**: Use -1 (sentinel, shows background color) for solid wall interiors

### Water
- 21, 22, 23 (cave water)

### Decorations
- **Rocks**: 3, 33, 107
- **Plants**: 35, 52
- **Crystal/gems**: Various decorative tiles in lower rows

### Background Color
Cave uses dark purple-gray: `[26, 16, 38, 255]`
Wall areas use -1 tiles to show this dark fill.
