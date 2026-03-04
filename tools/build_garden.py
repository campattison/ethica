#!/usr/bin/env python3
"""
build_garden.py - Garden zone map builder for Ethica game.

Generates the garden zone using BasicPlains-ALL tileset.
A tranquil walled garden with stone paths, flower beds,
tree groves, a central water feature, and philosopher NPCs.

Layout: 25x25 tiles (1600x1600px)
Philosophers: Anscombe (gatekeeper, south), Murdoch (gym, NW),
              McDowell (NE), Wolf (SW)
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
DST_BG = PROJECT_ROOT / "client/assets/images/monster-tamer/map/garden_level_background.png"
DST_FG = PROJECT_ROOT / "client/assets/images/monster-tamer/map/garden_level_foreground.png"
DST_JSON = PROJECT_ROOT / "client/assets/data/garden.json"

# ===========================================================================
# Tileset parameters (BasicPlains-ALL: 23 cols x 9 rows = 207 tiles at 16px)
# ===========================================================================
SRC_TILE = 16
SCALE = 4
DST_TILE = SRC_TILE * SCALE  # 64
COLS_TS = 23
ROWS_TS = 9
TOTAL_TILES = COLS_TS * ROWS_TS  # 207

# Map dimensions
MAP_W = 25
MAP_H = 25
MAP_PX_W = MAP_W * DST_TILE  # 1600
MAP_PX_H = MAP_H * DST_TILE  # 1600

# ===========================================================================
# Tile indices from BasicPlains-ALL catalog
# ===========================================================================

# Grass base tiles (confirmed green via pixel analysis — NOT 10-14 which are blue/sky)
GRASS_TILES = [8, 9, 42, 77, 78, 79, 134]

# Tree/canopy tiles (placed as collision objects)
TREE_CANOPY = [4, 18, 83]          # large dark canopies
TREE_TRUNK = [29]                   # stump/trunk piece
BUSH_TILES = [2, 3, 24, 25, 26]    # medium round bushes

# Stone path tiles (purple-gray brick — confirmed via pixel analysis)
PATH_TILES = [30, 31, 32, 93, 94, 95]

# Flower decoration tiles (green grass with white daisies — confirmed green)
FLOWER_TILES = [155, 156, 177, 178, 179]
FLOWER_BEIGE = [153, 154]           # flowers on beige/sand (confirmed beige)

# Water tiles
WATER_DEEP = [73]                   # dark navy
WATER_EDGE = [74]                   # blue with white edge

# Fence tiles
FENCE_POST = [1]                    # vertical fence posts

# Boulder/stone
BOULDER = [5, 46]

# Random seed
random.seed(101)

# ===========================================================================
# Map cell types
# ===========================================================================
CELL_GRASS = 0
CELL_TREE = 1       # collision
CELL_PATH = 2       # walkable
CELL_FLOWER = 3     # walkable decoration
CELL_WATER = 4      # collision
CELL_BUSH = 5       # collision
CELL_FENCE = 6      # collision
CELL_BOULDER = 7    # collision
CELL_FLOWER_B = 8   # beige flowers (walkable)

def design_garden() -> list[list[int]]:
    """
    Design the garden as a cell-type grid.

    Layout (25x25):
    - Rows 0-1:  Dense tree border (north)
    - Rows 23-24: Tree border with 5-tile entrance gap at bottom center
    - Cols 0-1:  Tree border (west)
    - Cols 23-24: Tree border (east)
    - Col 12:    Central stone path (north-south)
    - Row 12:    Cross path (east-west)
    - NW (rows 3-10, cols 3-10): Murdoch's meditation garden
    - NE (rows 3-10, cols 14-21): McDowell's grove
    - SW (rows 14-21, cols 3-10): Wolf's nature area
    - SE (rows 14-21, cols 14-21): Open flower field
    - Center (rows 11-13, cols 11-13): Water feature
    - Row 22, col 12: Anscombe gatekeeper
    """
    grid = [[CELL_GRASS] * MAP_W for _ in range(MAP_H)]

    def set_cell(r, c, v):
        if 0 <= r < MAP_H and 0 <= c < MAP_W:
            grid[r][c] = v

    def fill_rect(r1, c1, r2, c2, v):
        for r in range(r1, r2 + 1):
            for c in range(c1, c2 + 1):
                set_cell(r, c, v)

    # --- Tree borders ---
    fill_rect(0, 0, 1, MAP_W - 1, CELL_TREE)    # north (2 rows)
    fill_rect(MAP_H - 2, 0, MAP_H - 1, MAP_W - 1, CELL_TREE)  # south (2 rows)
    fill_rect(0, 0, MAP_H - 1, 1, CELL_TREE)    # west (2 cols)
    fill_rect(0, MAP_W - 2, MAP_H - 1, MAP_W - 1, CELL_TREE)  # east (2 cols)

    # --- Entrance gap at bottom center (cols 10-14, rows 23-24) ---
    fill_rect(23, 10, 24, 14, CELL_GRASS)  # clear trees for entrance

    # --- Central north-south path (col 12, rows 2-22) ---
    for r in range(2, 23):
        set_cell(r, 12, CELL_PATH)

    # --- East-west cross path (row 12, cols 2-22) ---
    for c in range(2, 23):
        set_cell(12, c, CELL_PATH)

    # --- Water feature at center (rows 11-13, cols 11-13) ---
    fill_rect(11, 11, 13, 13, CELL_WATER)
    set_cell(12, 12, CELL_PATH)  # stepping stone in center

    # --- NW quadrant: Murdoch's meditation garden ---
    # Flower border around a clearing
    for c in range(3, 11):
        set_cell(3, c, CELL_FLOWER)
        set_cell(10, c, CELL_FLOWER)
    for r in range(3, 11):
        set_cell(r, 3, CELL_FLOWER)
        set_cell(r, 10, CELL_FLOWER)
    # Interior path leading to center
    for r in range(4, 10):
        set_cell(r, 7, CELL_PATH)
    # Bench area (boulders)
    set_cell(6, 5, CELL_BOULDER)
    set_cell(6, 9, CELL_BOULDER)
    # Some bushes
    set_cell(4, 4, CELL_BUSH)
    set_cell(4, 9, CELL_BUSH)
    set_cell(9, 4, CELL_BUSH)
    set_cell(9, 9, CELL_BUSH)

    # --- NE quadrant: McDowell's philosophical grove ---
    # Tree cluster (mini grove)
    set_cell(4, 15, CELL_TREE)
    set_cell(4, 18, CELL_TREE)
    set_cell(4, 21, CELL_TREE)
    set_cell(7, 16, CELL_TREE)
    set_cell(7, 19, CELL_TREE)
    set_cell(9, 15, CELL_TREE)
    set_cell(9, 20, CELL_TREE)
    # Flowers scattered between trees
    set_cell(5, 16, CELL_FLOWER)
    set_cell(5, 19, CELL_FLOWER)
    set_cell(6, 17, CELL_FLOWER)
    set_cell(8, 16, CELL_FLOWER)
    set_cell(8, 18, CELL_FLOWER)
    set_cell(8, 20, CELL_FLOWER)
    # Path from center
    for c in range(14, 22):
        set_cell(6, c, CELL_PATH)

    # --- SW quadrant: Wolf's nature area ---
    # Dense flower beds (beige variant)
    fill_rect(15, 4, 16, 6, CELL_FLOWER_B)
    fill_rect(18, 7, 19, 9, CELL_FLOWER_B)
    fill_rect(20, 4, 21, 5, CELL_FLOWER_B)
    # Bushes as natural borders
    set_cell(14, 3, CELL_BUSH)
    set_cell(14, 10, CELL_BUSH)
    set_cell(17, 5, CELL_BUSH)
    set_cell(21, 8, CELL_BUSH)
    # Path from center
    for r in range(14, 22):
        set_cell(r, 7, CELL_PATH)

    # --- SE quadrant: Open flower field ---
    # Scattered flowers
    flower_positions = [
        (15, 15), (15, 19), (16, 17), (16, 21),
        (17, 14), (17, 18), (18, 16), (18, 20),
        (19, 15), (19, 19), (20, 17), (20, 21),
        (21, 14), (21, 18),
    ]
    for r, c in flower_positions:
        set_cell(r, c, CELL_FLOWER)

    # --- Fence posts along entrance path ---
    set_cell(22, 10, CELL_FENCE)
    set_cell(22, 14, CELL_FENCE)

    return grid


# ===========================================================================
# Tile selection
# ===========================================================================
def tile_for_cell(cell_type: int) -> int:
    if cell_type == CELL_GRASS:
        return random.choice(GRASS_TILES)
    elif cell_type == CELL_TREE:
        return random.choice(TREE_CANOPY + BUSH_TILES)
    elif cell_type == CELL_PATH:
        return random.choice(PATH_TILES)
    elif cell_type == CELL_FLOWER:
        return random.choice(FLOWER_TILES)
    elif cell_type == CELL_FLOWER_B:
        return random.choice(FLOWER_BEIGE)
    elif cell_type == CELL_WATER:
        return random.choice(WATER_DEEP)
    elif cell_type == CELL_BUSH:
        return random.choice(BUSH_TILES)
    elif cell_type == CELL_FENCE:
        return random.choice(FENCE_POST)
    elif cell_type == CELL_BOULDER:
        return random.choice(BOULDER)
    return random.choice(GRASS_TILES)


# ===========================================================================
# Collision and encounter layers
# ===========================================================================
COLLISION_TYPES = {CELL_TREE, CELL_WATER, CELL_BUSH, CELL_FENCE, CELL_BOULDER}

def build_collision(grid: list[list[int]]) -> list[int]:
    COLLISION_GID = 1
    data = []
    for r in range(MAP_H):
        for c in range(MAP_W):
            if grid[r][c] in COLLISION_TYPES:
                data.append(COLLISION_GID)
            else:
                data.append(0)
    return data


def build_encounter(grid: list[list[int]]) -> list[int]:
    """Encounter zones in the four garden quadrants (not on paths or features)."""
    ENCOUNTER_GID = 2
    data = []
    for r in range(MAP_H):
        for c in range(MAP_W):
            # Encounter in interior grass/flower areas (not border, not path, not obstacles)
            in_interior = (3 <= r <= 21 and 3 <= c <= 21)
            is_walkable_ground = grid[r][c] in (CELL_GRASS, CELL_FLOWER, CELL_FLOWER_B)
            if in_interior and is_walkable_ground:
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


def extract_tile(scaled: Image.Image, index: int) -> Image.Image:
    col = index % COLS_TS
    row = index // COLS_TS
    x = col * DST_TILE
    y = row * DST_TILE
    return scaled.crop((x, y, x + DST_TILE, y + DST_TILE))


# ===========================================================================
# Render PNGs
# ===========================================================================
def render_background(scaled: Image.Image, grid: list[list[int]]) -> Image.Image:
    # Green grass background fill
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
    """Transparent foreground layer."""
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

    # 2. Encounter group (area 5 for garden, tileType GRASS)
    layers.append({
        "id": 2, "name": "Encounter",
        "opacity": 1, "type": "group",
        "visible": False, "x": 0, "y": 0,
        "layers": [{
            "class": "encounter",
            "data": encounter_data,
            "height": MAP_H, "width": MAP_W,
            "id": 3, "name": "Encounter-Area-5",
            "opacity": 0.57, "type": "tilelayer",
            "visible": True, "x": 0, "y": 0,
            "properties": [
                {"name": "area", "type": "int", "value": 5},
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
        # Anscombe (gatekeeper) at entrance — tile (12, 22) — npcs.json id=18
        make_npc(5, 1, 18, "NPC1", 12 * 64, 22 * 64),
        # Murdoch (gym) in NW garden — tile (6, 7) — npcs.json id=5
        make_npc(6, 2, 5, "NPC2", 6 * 64, 7 * 64),
        # McDowell in NE grove — tile (17, 6) — npcs.json id=28 (NEW)
        make_npc(7, 3, 28, "NPC3", 17 * 64, 6 * 64),
        # Wolf in SW nature area — tile (6, 17) — npcs.json id=29 (NEW)
        make_npc(8, 4, 29, "NPC4", 6 * 64, 17 * 64),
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
            "height": 64, "width": 320,
            "id": 5, "name": "", "rotation": 0,
            "type": "entrance", "visible": True,
            "x": 10 * 64,   # col 10
            "y": 24 * 64 + 64,  # bottom edge of row 24
            "properties": [
                {"name": "connects_to", "type": "string", "value": "main_1"},
                {"name": "entrance_id", "type": "string", "value": "garden_1"},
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
            "x": 12 * 64, "y": 12 * 64,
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
    print("Ethica Garden Zone Builder")
    print("=" * 60)

    # Load and scale tileset
    print("\n[1/5] Loading and scaling tileset...")
    src = load_tileset()
    scaled = scale_tileset(src)
    DST_TILESET.parent.mkdir(parents=True, exist_ok=True)
    scaled.save(str(DST_TILESET))
    print(f"  Scaled tileset: {scaled.size[0]}x{scaled.size[1]} → {DST_TILESET}")

    # Design garden
    print("\n[2/5] Designing garden layout...")
    grid = design_garden()

    # Preview
    symbols = {
        CELL_GRASS: '.', CELL_TREE: 'T', CELL_PATH: '+',
        CELL_FLOWER: '*', CELL_WATER: '~', CELL_BUSH: 'B',
        CELL_FENCE: '|', CELL_BOULDER: 'o', CELL_FLOWER_B: '#',
    }
    print("\n  Garden preview:")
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
    print("\n[5/5] Generating garden.json...")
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
    print(f"  NPCs: Anscombe(18), Murdoch(5), McDowell(28), Wolf(29)")
    print(f"  Entrance: bottom → main_1 (entrance_id: garden_1)")
    print(f"  Encounters: area 5, tileType GRASS")


if __name__ == "__main__":
    main()
