#!/usr/bin/env python3
"""
build_emotive_fields.py - Emotive Fields zone map builder for Ethica game.

Generates a wide open field with varied grass regions, scattered
flowers, and minimal obstacles. The openness represents the
emotivists' view of ethics as expression rather than structure.

Layout: 30x25 tiles (1920x1600px)
Philosophers: Moore (NW), Ayer (gym, center), Stevenson (SW), Dewey (border, SE)
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

from PIL import Image

# ===========================================================================
# Paths
# ===========================================================================
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_TILESET = PROJECT_ROOT / "client/assets/images/tilesets/sources/BasicPlains-ALL.png"
DST_TILESET = PROJECT_ROOT / "client/assets/images/tilesets/basicplains_64.png"
DST_BG = PROJECT_ROOT / "client/assets/images/monster-tamer/map/emotive_fields_level_background.png"
DST_FG = PROJECT_ROOT / "client/assets/images/monster-tamer/map/emotive_fields_level_foreground.png"
DST_JSON = PROJECT_ROOT / "client/assets/data/emotive_fields.json"

# ===========================================================================
# Tileset parameters (BasicPlains-ALL: 23 cols x 9 rows = 207 tiles at 16px)
# ===========================================================================
SRC_TILE = 16
SCALE = 4
DST_TILE = SRC_TILE * SCALE  # 64
COLS_TS = 23
ROWS_TS = 9

# Map dimensions
MAP_W = 30
MAP_H = 25
MAP_PX_W = MAP_W * DST_TILE  # 1920
MAP_PX_H = MAP_H * DST_TILE  # 1600

# ===========================================================================
# Tile indices from BasicPlains-ALL catalog
# ===========================================================================

# Standard green grass (confirmed via pixel analysis — NOT 10-14 which are blue/sky)
GRASS_STD = [8, 9, 42, 77, 78, 79, 134]

# Warm beige/sand grass (for mood variation in "bright" and "passionate" zones)
GRASS_LIGHT = [110, 131, 132, 133]

# Tree/canopy tiles
TREE_CANOPY = [4, 18, 83]
BUSH_TILES = [2, 3, 24, 25, 26]

# Stone path tiles (purple-gray brick — confirmed via pixel analysis)
PATH_TILES = [30, 31, 32, 93, 94, 95]

# Flower tiles (green grass with white daisies — confirmed green)
FLOWER_GREEN = [155, 156, 177, 178, 179]
FLOWER_BEIGE = [153, 154]           # flowers on beige/sand (confirmed beige)

# Water tiles
WATER_DEEP = [73]

# Fence
FENCE_POST = [1]

# Boulder
BOULDER = [5, 46]

# Random seed
random.seed(202)

# ===========================================================================
# Map cell types
# ===========================================================================
CELL_GRASS_STD = 0
CELL_GRASS_LIGHT = 1
CELL_TREE = 2       # collision
CELL_PATH = 3       # walkable
CELL_FLOWER_G = 4   # walkable
CELL_FLOWER_B = 5   # walkable
CELL_WATER = 6      # collision
CELL_BUSH = 7       # collision
CELL_BOULDER = 8    # collision

COLLISION_TYPES = {CELL_TREE, CELL_WATER, CELL_BUSH, CELL_BOULDER}


def design_emotive_fields() -> list[list[int]]:
    """
    Design the emotive fields as a cell-type grid.

    Layout (30x25):
    - Single-row tree border on all edges (sparse, just enough to bound)
    - 3-tile entrance gap at bottom center
    - Large open grass areas with mood zones:
      - NW (rows 2-11, cols 2-13): "Bright" zone (lighter grass, flowers)
      - NE (rows 2-11, cols 16-27): "Contemplative" zone (std grass, scattered stones)
      - SW (rows 13-22, cols 2-13): "Passionate" zone (dense flowers, warm grass)
      - SE (rows 13-22, cols 16-27): "Pragmatic" zone (paths, organized)
    - Winding path connecting zones
    - Central clearing for Ayer (gym)
    """
    grid = [[CELL_GRASS_STD] * MAP_W for _ in range(MAP_H)]

    def set_cell(r, c, v):
        if 0 <= r < MAP_H and 0 <= c < MAP_W:
            grid[r][c] = v

    def fill_rect(r1, c1, r2, c2, v):
        for r in range(r1, r2 + 1):
            for c in range(c1, c2 + 1):
                set_cell(r, c, v)

    # --- Sparse tree border (single row/col) ---
    for c in range(MAP_W):
        set_cell(0, c, CELL_TREE)
        set_cell(MAP_H - 1, c, CELL_TREE)
    for r in range(MAP_H):
        set_cell(r, 0, CELL_TREE)
        set_cell(r, MAP_W - 1, CELL_TREE)

    # --- Entrance gap (cols 13-16, row 24) ---
    for c in range(13, 17):
        set_cell(MAP_H - 1, c, CELL_GRASS_STD)

    # --- NW "Bright" zone: lighter grass with flowers ---
    fill_rect(2, 2, 11, 13, CELL_GRASS_LIGHT)
    # Flower clusters
    bright_flowers = [
        (3, 4), (3, 8), (4, 6), (4, 10),
        (5, 3), (5, 7), (5, 11), (6, 5), (6, 9),
        (7, 4), (7, 8), (7, 12), (8, 6), (8, 10),
        (9, 3), (9, 7), (9, 11), (10, 5), (10, 9),
    ]
    for r, c in bright_flowers:
        set_cell(r, c, CELL_FLOWER_G)

    # --- NE "Contemplative" zone: standard grass, scattered boulders ---
    # A few boulders for sitting/thinking
    ne_boulders = [(3, 20), (5, 24), (7, 18), (9, 22), (10, 26)]
    for r, c in ne_boulders:
        set_cell(r, c, CELL_BOULDER)
    # Some bushes
    ne_bushes = [(4, 17), (6, 26), (8, 19), (11, 23)]
    for r, c in ne_bushes:
        set_cell(r, c, CELL_BUSH)

    # --- SW "Passionate" zone: dense flowers on warm grass ---
    fill_rect(13, 2, 22, 13, CELL_GRASS_LIGHT)
    passionate_flowers = [
        (14, 3), (14, 5), (14, 7), (14, 9), (14, 11),
        (15, 4), (15, 6), (15, 8), (15, 10), (15, 12),
        (16, 3), (16, 5), (16, 7), (16, 9), (16, 11),
        (17, 4), (17, 6), (17, 8), (17, 10),
        (18, 3), (18, 5), (18, 7), (18, 9), (18, 11),
        (19, 4), (19, 6), (19, 8), (19, 10), (19, 12),
        (20, 3), (20, 7), (20, 11),
        (21, 5), (21, 9),
    ]
    for r, c in passionate_flowers:
        set_cell(r, c, CELL_FLOWER_B)

    # --- SE "Pragmatic" zone: organized paths ---
    # Grid of paths
    for c in range(17, 27):
        set_cell(15, c, CELL_PATH)
        set_cell(19, c, CELL_PATH)
    for r in range(13, 23):
        set_cell(r, 20, CELL_PATH)
        set_cell(r, 24, CELL_PATH)
    # Some flowers along paths
    se_flowers = [(14, 18), (14, 22), (16, 19), (16, 23),
                  (18, 18), (18, 22), (20, 19), (20, 23)]
    for r, c in se_flowers:
        set_cell(r, c, CELL_FLOWER_G)

    # --- Central winding path ---
    # North-south spine (col 15, rows 2-22)
    for r in range(2, 23):
        set_cell(r, 15, CELL_PATH)
    # East-west crossing (row 12, cols 2-27)
    for c in range(2, 28):
        set_cell(12, c, CELL_PATH)
    # Path to entrance (col 15, rows 22-24)
    for r in range(22, MAP_H):
        set_cell(r, 15, CELL_PATH)
        set_cell(r, 14, CELL_PATH)

    # --- Central clearing for Ayer (gym) ---
    # Small clearing at intersection (rows 11-13, cols 14-16 already path/grass)
    # Add some space
    fill_rect(10, 13, 11, 17, CELL_GRASS_STD)
    set_cell(10, 15, CELL_PATH)
    set_cell(11, 15, CELL_PATH)

    # --- Small water feature in NW bright zone ---
    set_cell(6, 3, CELL_WATER)
    set_cell(6, 4, CELL_WATER)
    set_cell(7, 3, CELL_WATER)

    return grid


# ===========================================================================
# Tile selection
# ===========================================================================
def tile_for_cell(cell_type: int) -> int:
    if cell_type == CELL_GRASS_STD:
        return random.choice(GRASS_STD)
    elif cell_type == CELL_GRASS_LIGHT:
        return random.choice(GRASS_LIGHT)
    elif cell_type == CELL_TREE:
        return random.choice(TREE_CANOPY + BUSH_TILES)
    elif cell_type == CELL_PATH:
        return random.choice(PATH_TILES)
    elif cell_type == CELL_FLOWER_G:
        return random.choice(FLOWER_GREEN)
    elif cell_type == CELL_FLOWER_B:
        return random.choice(FLOWER_BEIGE)
    elif cell_type == CELL_WATER:
        return random.choice(WATER_DEEP)
    elif cell_type == CELL_BUSH:
        return random.choice(BUSH_TILES)
    elif cell_type == CELL_BOULDER:
        return random.choice(BOULDER)
    return random.choice(GRASS_STD)


# ===========================================================================
# Collision and encounter layers
# ===========================================================================
def build_collision(grid: list[list[int]]) -> list[int]:
    COLLISION_GID = 1
    data = []
    for r in range(MAP_H):
        for c in range(MAP_W):
            data.append(COLLISION_GID if grid[r][c] in COLLISION_TYPES else 0)
    return data


def build_encounter(grid: list[list[int]]) -> list[int]:
    """Encounter zones on walkable grass/flower tiles in interior."""
    ENCOUNTER_GID = 2
    walkable_ground = {CELL_GRASS_STD, CELL_GRASS_LIGHT, CELL_FLOWER_G, CELL_FLOWER_B}
    data = []
    for r in range(MAP_H):
        for c in range(MAP_W):
            in_interior = (2 <= r <= 22 and 2 <= c <= 27)
            if in_interior and grid[r][c] in walkable_ground:
                data.append(ENCOUNTER_GID)
            else:
                data.append(0)
    return data


# ===========================================================================
# Tileset helpers
# ===========================================================================
def load_tileset() -> Image.Image:
    if not SRC_TILESET.exists():
        sys.exit(f"ERROR: Source tileset not found at {SRC_TILESET}")
    return Image.open(SRC_TILESET).convert("RGBA")


def scale_tileset(src: Image.Image) -> Image.Image:
    return src.resize((src.width * SCALE, src.height * SCALE), Image.NEAREST)


def extract_tile(scaled: Image.Image, index: int) -> int:
    col = index % COLS_TS
    row = index // COLS_TS
    x = col * DST_TILE
    y = row * DST_TILE
    return scaled.crop((x, y, x + DST_TILE, y + DST_TILE))


# ===========================================================================
# Render PNGs
# ===========================================================================
def render_background(scaled: Image.Image, grid: list[list[int]]) -> Image.Image:
    bg = Image.new("RGBA", (MAP_PX_W, MAP_PX_H), (76, 140, 64, 255))
    for r in range(MAP_H):
        for c in range(MAP_W):
            tile_idx = tile_for_cell(grid[r][c])
            tile = extract_tile(scaled, tile_idx)
            x = c * DST_TILE
            y = r * DST_TILE
            bg.paste(tile, (x, y), tile)
    return bg


def render_foreground() -> Image.Image:
    return Image.new("RGBA", (MAP_PX_W, MAP_PX_H), (0, 0, 0, 0))


# ===========================================================================
# Tiled JSON
# ===========================================================================
def build_tiled_json(collision_data: list[int], encounter_data: list[int]) -> dict:
    layers = []

    # 1. Collision
    layers.append({
        "data": collision_data,
        "height": MAP_H, "width": MAP_W,
        "id": 1, "name": "Collision",
        "opacity": 0.6, "type": "tilelayer",
        "visible": False, "x": 0, "y": 0,
    })

    # 2. Encounter group (area 6 for emotive_fields, tileType GRASS)
    layers.append({
        "id": 2, "name": "Encounter",
        "opacity": 1, "type": "group",
        "visible": False, "x": 0, "y": 0,
        "layers": [{
            "class": "encounter",
            "data": encounter_data,
            "height": MAP_H, "width": MAP_W,
            "id": 3, "name": "Encounter-Area-6",
            "opacity": 0.57, "type": "tilelayer",
            "visible": True, "x": 0, "y": 0,
            "properties": [
                {"name": "area", "type": "int", "value": 6},
                {"name": "tileType", "propertytype": "encounterTileType",
                 "type": "string", "value": "GRASS"},
            ],
        }],
    })

    # 3. NPC group
    def make_npc(layer_id, obj_id, npc_id, name, x, y, movement="IDLE"):
        return {
            "draworder": "topdown", "id": layer_id,
            "name": name, "opacity": 1,
            "type": "objectgroup", "visible": True,
            "x": 0, "y": 0,
            "objects": [{
                "height": 0, "width": 0, "id": obj_id,
                "name": "npc", "rotation": 0,
                "type": "npc", "visible": True,
                "x": x, "y": y,
                "properties": [
                    {"name": "id", "type": "int", "value": npc_id},
                    {"name": "movement_pattern", "propertytype": "npc_movement",
                     "type": "string", "value": movement},
                ],
            }],
        }

    npc_layers = [
        # Moore in NW bright zone — tile (8, 5) — npcs.json id=16
        make_npc(5, 1, 16, "NPC1", 8 * 64, 5 * 64),
        # Ayer (gym) at center — tile (15, 12) — npcs.json id=17
        make_npc(6, 2, 17, "NPC2", 15 * 64, 12 * 64),
        # Stevenson in SW — tile (8, 17) — npcs.json id=31 (NEW)
        make_npc(7, 3, 31, "NPC3", 8 * 64, 17 * 64),
        # Dewey at SE border — tile (22, 20) — npcs.json id=30 (NEW)
        make_npc(8, 4, 30, "NPC4", 22 * 64, 20 * 64),
    ]

    layers.append({
        "id": 4, "name": "NPC", "opacity": 1,
        "type": "group", "visible": False,
        "x": 0, "y": 0, "layers": npc_layers,
    })

    # 4. Scene-Transitions (entrance at bottom center)
    layers.append({
        "draworder": "topdown", "id": 9,
        "name": "Scene-Transitions", "opacity": 1,
        "type": "objectgroup", "visible": False,
        "x": 0, "y": 0,
        "objects": [{
            "height": 64, "width": 256,
            "id": 5, "name": "", "rotation": 0,
            "type": "entrance", "visible": True,
            "x": 13 * 64,   # col 13
            "y": 24 * 64 + 64,  # bottom edge
            "properties": [
                {"name": "connects_to", "type": "string", "value": "main_1"},
                {"name": "entrance_id", "type": "string", "value": "emotive_fields_1"},
                {"name": "is_building", "type": "bool", "value": False},
            ],
        }],
    })

    # 5. Camera-Bounds
    layers.append({
        "draworder": "topdown", "id": 10,
        "name": "Camera-Bounds", "opacity": 0.31,
        "type": "objectgroup", "visible": True,
        "x": 0, "y": 0,
        "objects": [{
            "height": MAP_PX_H, "width": MAP_PX_W,
            "id": 6, "name": "", "rotation": 0,
            "type": "cameraBounds", "visible": True,
            "x": 0, "y": 0,
            "properties": [{"name": "id", "type": "int", "value": 1}],
        }],
    })

    # 6. Area-Metadata
    layers.append({
        "draworder": "topdown", "id": 11,
        "name": "Area-Metadata", "opacity": 1,
        "type": "objectgroup", "visible": False,
        "x": 0, "y": 0,
        "objects": [{
            "height": 64, "width": 64,
            "id": 7, "name": "", "rotation": 0,
            "type": "area_metadata", "visible": True,
            "x": 15 * 64, "y": 12 * 64,
            "properties": [
                {"name": "faint_location", "type": "string", "value": "building_1"},
                {"name": "id", "type": "int", "value": 0},
            ],
        }],
    })

    return {
        "compressionlevel": -1,
        "height": MAP_H, "width": MAP_W,
        "infinite": False,
        "orientation": "orthogonal",
        "renderorder": "right-down",
        "tiledversion": "1.10.0",
        "tileheight": DST_TILE, "tilewidth": DST_TILE,
        "type": "map", "version": "1.10",
        "nextlayerid": 12, "nextobjectid": 8,
        "layers": layers,
        "tilesets": [
            {
                "columns": 1, "firstgid": 1,
                "image": "season-2-initial-assets/tiled/assets/collision.png",
                "imageheight": 64, "imagewidth": 64,
                "margin": 0, "spacing": 0,
                "name": "collision",
                "tilecount": 1, "tileheight": 64, "tilewidth": 64,
            },
            {
                "columns": 1, "firstgid": 2,
                "image": "season-2-initial-assets/tiled/assets/encounter.png",
                "imageheight": 64, "imagewidth": 64,
                "margin": 0, "spacing": 0,
                "name": "encounter",
                "tilecount": 1, "tileheight": 64, "tilewidth": 64,
            },
        ],
    }


# ===========================================================================
# Main
# ===========================================================================
def main():
    print("=" * 60)
    print("Ethica Emotive Fields Zone Builder")
    print("=" * 60)

    # Load and scale tileset
    print("\n[1/5] Loading and scaling tileset...")
    src = load_tileset()
    scaled = scale_tileset(src)
    DST_TILESET.parent.mkdir(parents=True, exist_ok=True)
    scaled.save(str(DST_TILESET))
    print(f"  Scaled tileset: {scaled.size[0]}x{scaled.size[1]} → {DST_TILESET}")

    # Design fields
    print("\n[2/5] Designing emotive fields layout...")
    grid = design_emotive_fields()

    # Preview
    symbols = {
        CELL_GRASS_STD: '.', CELL_GRASS_LIGHT: ',', CELL_TREE: 'T',
        CELL_PATH: '+', CELL_FLOWER_G: '*', CELL_FLOWER_B: '#',
        CELL_WATER: '~', CELL_BUSH: 'B', CELL_BOULDER: 'o',
    }
    print("\n  Emotive Fields preview:")
    for r in range(MAP_H):
        row_str = "  "
        for c in range(MAP_W):
            row_str += symbols.get(grid[r][c], '?')
        print(f"  {r:2d}: {row_str}")

    # Build data layers
    print("\n[3/5] Building collision and encounter data...")
    collision = build_collision(grid)
    encounter = build_encounter(grid)
    blocked = sum(1 for v in collision if v != 0)
    enc_count = sum(1 for v in encounter if v != 0)
    print(f"  Collision tiles: {blocked}")
    print(f"  Encounter tiles: {enc_count}")

    # Render PNGs
    print("\n[4/5] Rendering map images...")
    bg = render_background(scaled, grid)
    DST_BG.parent.mkdir(parents=True, exist_ok=True)
    bg.save(str(DST_BG))
    print(f"  Background: {DST_BG} ({bg.size[0]}x{bg.size[1]})")

    fg = render_foreground()
    fg.save(str(DST_FG))
    print(f"  Foreground: {DST_FG} (transparent)")

    # Generate JSON
    print("\n[5/5] Generating emotive_fields.json...")
    tiled_json = build_tiled_json(collision, encounter)
    DST_JSON.parent.mkdir(parents=True, exist_ok=True)
    with open(str(DST_JSON), "w") as f:
        json.dump(tiled_json, f, indent=1)
    print(f"  JSON: {DST_JSON}")

    # Summary
    print("\n" + "=" * 60)
    print("BUILD COMPLETE")
    print("=" * 60)
    print(f"  Map: {MAP_W}x{MAP_H} tiles ({MAP_PX_W}x{MAP_PX_H}px)")
    print(f"  NPCs: Moore(16), Ayer(17), Stevenson(31), Dewey(30)")
    print(f"  Entrance: bottom → main_1 (entrance_id: emotive_fields_1)")
    print(f"  Encounters: area 6, tileType GRASS")


if __name__ == "__main__":
    main()
