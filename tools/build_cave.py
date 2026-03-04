#!/usr/bin/env python3
"""
build_cave.py - Cave zone map builder for Ethica game.

Generates the cave zone with proper tile selection from the
Beach-and-caves ALL tileset. Uses edge-aware auto-tiling for
wall/floor transitions.

Outputs:
  - Scaled tileset PNG (64px tiles)
  - Cave background PNG
  - Cave foreground PNG (transparent overlay)
  - cave.json (Tiled-format map data)
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw

# ===========================================================================
# Paths (uses in-project tilesets, not Downloads)
# ===========================================================================
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_TILESET = PROJECT_ROOT / "client/assets/images/tilesets/sources/Beach-and-caves-ALL.png"
DST_TILESET = PROJECT_ROOT / "client/assets/images/tilesets/beach_caves_64.png"
DST_BG = PROJECT_ROOT / "client/assets/images/monster-tamer/map/cave_level_background.png"
DST_FG = PROJECT_ROOT / "client/assets/images/monster-tamer/map/cave_level_foreground.png"
DST_JSON = PROJECT_ROOT / "client/assets/data/cave.json"

# ===========================================================================
# Tileset parameters
# ===========================================================================
SRC_TILE = 16
SCALE = 4
DST_TILE = SRC_TILE * SCALE  # 64
COLS_TS = 15
ROWS_TS = 24
TOTAL_TILES = COLS_TS * ROWS_TS  # 360

# Map dimensions (in tiles)
MAP_W = 25
MAP_H = 30
MAP_PX_W = MAP_W * DST_TILE  # 1600
MAP_PX_H = MAP_H * DST_TILE  # 1920

# ===========================================================================
# CORRECT tile indices from visual catalog inspection
#
# Strategy: wall areas use NO tile (dark background fill shows through).
# Only floor areas and edges get tiles placed. This creates a clean
# dark-rock-surrounding-lighter-floor cave aesthetic.
# ===========================================================================

# WALL_FILL = -1 means "don't place a tile, let dark background show"
WALL_FILL_SENTINEL = -1

# Cave floor tiles (light purple-gray stone and beige stone, walkable)
FLOOR_TILES = [93, 94, 95, 78, 79, 90, 91]

# Wall edge tiles: placed at the 1-tile border between floor and wall.
# These create the visual transition (shadow/overhang effect).
# 75, 76: Rounded purple-gray stone tops (south-facing wall edge)
# 45, 46: Beige cliff tops (north-facing edge)
# 60, 61: Gray cliff left sides
# 62, 63: Gray cliff right sides
WALL_EDGE_TOP = [75, 76]      # floor is south of this wall tile
WALL_EDGE_BOTTOM = [45, 46]   # floor is north of this wall tile
WALL_EDGE_LEFT = [60, 61]     # floor is east of this wall tile
WALL_EDGE_RIGHT = [62, 63]    # floor is west of this wall tile
WALL_CORNER_TL = [75]
WALL_CORNER_TR = [76]
WALL_CORNER_BL = [45]
WALL_CORNER_BR = [46]

# Water tiles (blue diagonal stripes)
WATER = [21, 22, 23]

# Rock/boulder decoration (obstacles on floor)
ROCKS = [3, 33, 107]

# Cave plants (dark green, decorative)
PLANTS = [35, 52]

# Random seed for reproducibility
random.seed(42)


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
# Cave shape definition (boolean grid: True = walkable floor)
# ===========================================================================
def design_cave_shape() -> list[list[bool]]:
    """
    Design the cave as a boolean grid.
    True = floor (walkable), False = wall (solid rock).

    Layout:
    - Rows 0-4:   Hidden area with Nietzsche (narrow, secret)
    - Rows 5-9:   Plato alcove (left), Kant alcove (right), narrow center passage
    - Rows 10-19: Main cavern (large open area, encounters here)
    - Rows 20-24: Hobbes gate (narrow passage)
    - Rows 25-28: Entry chamber
    - Row 29:     Cave entrance (5-tile opening at bottom)
    """
    grid = [[False] * MAP_W for _ in range(MAP_H)]

    def carve(r, c):
        if 0 <= r < MAP_H and 0 <= c < MAP_W:
            grid[r][c] = True

    def carve_rect(r1, c1, r2, c2):
        for r in range(r1, r2 + 1):
            for c in range(c1, c2 + 1):
                carve(r, c)

    # --- Nietzsche's hidden chamber (rows 1-3, cols 10-14) ---
    carve_rect(1, 10, 3, 14)

    # --- Narrow passage connecting hidden area to gym level (row 4, cols 11-13) ---
    carve_rect(4, 11, 4, 13)

    # --- Plato's gym alcove (rows 5-8, cols 3-7) ---
    carve_rect(5, 3, 8, 7)

    # --- Center connecting passage (rows 5-9, cols 11-13) ---
    carve_rect(5, 11, 9, 13)

    # --- Kant's gym alcove (rows 5-8, cols 17-21) ---
    carve_rect(5, 17, 8, 21)

    # --- Connections from alcoves to center passage ---
    # Plato side: row 8, cols 7-11
    carve_rect(8, 7, 9, 11)
    # Kant side: row 8, cols 13-17
    carve_rect(8, 13, 9, 17)

    # --- Main cavern (rows 10-19, cols 3-21) ---
    carve_rect(10, 3, 19, 21)

    # --- Hobbes gate passage (rows 20-24, cols 8-16) ---
    carve_rect(20, 8, 24, 16)

    # --- Entry chamber (rows 25-28, cols 5-19) ---
    carve_rect(25, 5, 28, 19)

    # --- Cave entrance (row 29, cols 10-14 — 5-tile opening) ---
    carve_rect(29, 10, 29, 14)

    return grid


# ===========================================================================
# Decoration placement (water pools, rocks, plants)
# ===========================================================================
# Each entry: (row, col, type)  where type = 'water', 'rock', 'plant'
DECORATIONS = [
    # Water pool in main cavern (left side, rows 12-13, cols 5-6)
    (12, 5, 'water'), (12, 6, 'water'),
    (13, 5, 'water'), (13, 6, 'water'),
    # Water pool in main cavern (right side, rows 16-17, cols 18-19)
    (16, 18, 'water'), (16, 19, 'water'),
    (17, 18, 'water'), (17, 19, 'water'),
    # Rocks scattered in main cavern
    (11, 8, 'rock'), (11, 16, 'rock'),
    (14, 12, 'rock'), (18, 7, 'rock'), (18, 17, 'rock'),
    # Plants near water
    (12, 7, 'plant'), (13, 4, 'plant'),
    (16, 17, 'plant'), (17, 20, 'plant'),
    # Plants in Nietzsche's chamber
    (2, 11, 'plant'), (2, 13, 'plant'),
    # Plants in entry chamber
    (26, 6, 'plant'), (26, 18, 'plant'),
]


# ===========================================================================
# Auto-tile: select tile based on neighbors
# ===========================================================================
def select_tile(grid: list[list[bool]], r: int, c: int) -> int:
    """Select the appropriate tile index for position (r, c)."""
    is_floor = grid[r][c]

    # Check for decoration overrides
    for dr, dc, dtype in DECORATIONS:
        if dr == r and dc == c:
            if dtype == 'water':
                return random.choice(WATER)
            elif dtype == 'rock':
                return random.choice(ROCKS)
            elif dtype == 'plant':
                return random.choice(PLANTS)

    if is_floor:
        # Walkable floor — pick a random floor tile for variety
        return random.choice(FLOOR_TILES)

    # Wall tile — check if any neighbor is floor to determine edge type
    def is_open(rr, cc):
        if 0 <= rr < MAP_H and 0 <= cc < MAP_W:
            return grid[rr][cc]
        return False  # outside map = wall

    n = is_open(r - 1, c)  # north
    s = is_open(r + 1, c)  # south
    w = is_open(r, c - 1)  # west
    e = is_open(r, c + 1)  # east

    # Edge tiles: wall adjacent to floor
    if s and not n and not w and not e:
        return random.choice(WALL_EDGE_TOP)  # floor is south, show wall face
    if n and not s and not w and not e:
        return random.choice(WALL_EDGE_BOTTOM)  # floor is north
    if e and not w and not n and not s:
        return random.choice(WALL_EDGE_LEFT)  # floor is east
    if w and not e and not n and not s:
        return random.choice(WALL_EDGE_RIGHT)  # floor is west

    # Corner cases (two adjacent floor edges)
    if s and e:
        return random.choice(WALL_CORNER_TL)
    if s and w:
        return random.choice(WALL_CORNER_TR)
    if n and e:
        return random.choice(WALL_CORNER_BL)
    if n and w:
        return random.choice(WALL_CORNER_BR)

    # Interior wall (no floor neighbors) — no tile, dark bg shows through
    return WALL_FILL_SENTINEL


def build_layout(grid: list[list[bool]]) -> list[list[int]]:
    """Convert boolean grid to tile index grid using auto-tiling."""
    layout = []
    for r in range(MAP_H):
        row = []
        for c in range(MAP_W):
            row.append(select_tile(grid, r, c))
        layout.append(row)
    return layout


# ===========================================================================
# Collision and encounter layers
# ===========================================================================
def build_collision(grid: list[list[bool]]) -> list[int]:
    """Build collision data. Blocked = wall, water, rock."""
    COLLISION_GID = 1  # firstgid of collision tileset
    blocked = set()
    # Water and rock positions from decorations
    for dr, dc, dtype in DECORATIONS:
        if dtype in ('water', 'rock'):
            blocked.add((dr, dc))

    data = []
    for r in range(MAP_H):
        for c in range(MAP_W):
            if not grid[r][c] or (r, c) in blocked:
                data.append(COLLISION_GID)
            else:
                data.append(0)
    return data


def build_encounter(grid: list[list[bool]]) -> list[int]:
    """Build encounter data. Only in main cavern (rows 10-19), on walkable floor."""
    ENCOUNTER_GID = 2  # firstgid of encounter tileset
    blocked = set()
    for dr, dc, dtype in DECORATIONS:
        blocked.add((dr, dc))

    data = []
    for r in range(MAP_H):
        for c in range(MAP_W):
            if 10 <= r <= 19 and grid[r][c] and (r, c) not in blocked:
                data.append(ENCOUNTER_GID)
            else:
                data.append(0)
    return data


# ===========================================================================
# Render PNGs
# ===========================================================================
def render_background(scaled: Image.Image, layout: list[list[int]]) -> Image.Image:
    # Dark purple-gray background = solid cave rock
    bg = Image.new("RGBA", (MAP_PX_W, MAP_PX_H), (26, 16, 38, 255))
    for r in range(MAP_H):
        for c in range(MAP_W):
            tile_idx = layout[r][c]
            if tile_idx == WALL_FILL_SENTINEL:
                continue  # leave dark background
            tile = extract_tile(scaled, tile_idx)
            x = c * DST_TILE
            y = r * DST_TILE
            bg.paste(tile, (x, y), tile)
    return bg


def render_foreground(scaled: Image.Image, layout: list[list[int]]) -> Image.Image:
    """Transparent foreground — can add overhanging elements later."""
    return Image.new("RGBA", (MAP_PX_W, MAP_PX_H), (0, 0, 0, 0))


# ===========================================================================
# Tiled JSON generation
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

    # 2. Encounter group
    layers.append({
        "id": 2, "name": "Encounter",
        "opacity": 1, "type": "group",
        "visible": False, "x": 0, "y": 0,
        "layers": [{
            "class": "encounter",
            "data": encounter_data,
            "height": MAP_H, "width": MAP_W,
            "id": 3, "name": "Encounter-Area-4",
            "opacity": 0.57, "type": "tilelayer",
            "visible": True, "x": 0, "y": 0,
            "properties": [
                {"name": "area", "type": "int", "value": 4},
                {"name": "tileType", "propertytype": "encounterTileType",
                 "type": "string", "value": "NONE"},
            ],
        }],
    })

    # 3. NPC group
    def make_npc(layer_id, obj_id, npc_id, name, x, y):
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
                     "type": "string", "value": "IDLE"},
                ],
            }],
        }

    npc_layers = [
        # Hobbes at tile (12, 22) → pixel (768, 1408) — npcs.json id=14
        make_npc(5, 1, 14, "NPC1", 12 * 64, 22 * 64),
        # Plato at tile (5, 7) → pixel (320, 448) — npcs.json id=3
        make_npc(6, 2, 3, "NPC2", 5 * 64, 7 * 64),
        # Kant at tile (19, 7) → pixel (1216, 448) — npcs.json id=4
        make_npc(7, 3, 4, "NPC3", 19 * 64, 7 * 64),
        # Nietzsche at tile (12, 2) → pixel (768, 128) — npcs.json id=11
        make_npc(8, 4, 11, "NPC4", 12 * 64, 2 * 64),
    ]

    layers.append({
        "id": 4, "name": "NPC", "opacity": 1,
        "type": "group", "visible": False,
        "x": 0, "y": 0, "layers": npc_layers,
    })

    # 4. Scene-Transitions
    layers.append({
        "draworder": "topdown", "id": 9,
        "name": "Scene-Transitions", "opacity": 1,
        "type": "objectgroup", "visible": False,
        "x": 0, "y": 0,
        "objects": [{
            "height": 64, "width": 320,
            "id": 5, "name": "", "rotation": 0,
            "type": "entrance", "visible": True,
            "x": 10 * 64,  # col 10
            "y": 29 * 64 + 64,  # bottom of row 29
            "properties": [
                {"name": "connects_to", "type": "string", "value": "main_1"},
                {"name": "entrance_id", "type": "string", "value": "cave_1"},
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
            "x": 12 * 64, "y": 15 * 64,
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
    print("Ethica Cave Zone Builder v2")
    print("=" * 60)

    # Load and scale tileset
    print("\n[1/5] Loading and scaling tileset...")
    src = load_tileset()
    scaled = scale_tileset(src)
    DST_TILESET.parent.mkdir(parents=True, exist_ok=True)
    scaled.save(str(DST_TILESET))
    print(f"  Scaled tileset: {scaled.size[0]}x{scaled.size[1]} → {DST_TILESET}")

    # Design cave shape
    print("\n[2/5] Designing cave shape...")
    grid = design_cave_shape()
    floor_count = sum(sum(1 for c in row if c) for row in grid)
    print(f"  Floor tiles: {floor_count}/{MAP_W * MAP_H}")

    # Preview
    print("\n  Cave shape preview:")
    for r in range(MAP_H):
        row_str = "  "
        for c in range(MAP_W):
            deco = None
            for dr, dc, dt in DECORATIONS:
                if dr == r and dc == c:
                    deco = dt
                    break
            if deco == 'water':
                row_str += '~'
            elif deco == 'rock':
                row_str += 'o'
            elif deco == 'plant':
                row_str += '*'
            elif grid[r][c]:
                row_str += '.'
            else:
                row_str += '#'
        print(f"  {r:2d}: {row_str}")

    # Build tile layout via auto-tiling
    print("\n[3/5] Auto-tiling...")
    layout = build_layout(grid)
    collision = build_collision(grid)
    encounter = build_encounter(grid)

    blocked = sum(1 for v in collision if v != 0)
    enc_count = sum(1 for v in encounter if v != 0)
    print(f"  Collision tiles: {blocked}")
    print(f"  Encounter tiles: {enc_count}")

    # Render PNGs
    print("\n[4/5] Rendering map images...")
    bg = render_background(scaled, layout)
    bg.save(str(DST_BG))
    print(f"  Background: {DST_BG} ({bg.size[0]}x{bg.size[1]})")

    fg = render_foreground(scaled, layout)
    fg.save(str(DST_FG))
    print(f"  Foreground: {DST_FG} (transparent)")

    # Generate JSON
    print("\n[5/5] Generating cave.json...")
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
    print(f"  NPCs: Hobbes(30), Plato(31), Kant(32), Nietzsche(33)")
    print(f"  Entrance: bottom → main_1 (entrance_id: cave_1)")
    print(f"  Encounters: area 4, tileType NONE")


if __name__ == "__main__":
    main()
