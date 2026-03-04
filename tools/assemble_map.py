#!/usr/bin/env python3
"""Universal map assembler for Ethica.

Reads a zone spec JSON and outputs:
  - {zone}_level_background.png
  - {zone}_level_foreground.png
  - {zone}.json (Tiled-format tilemap)

Zero design logic — purely mechanical compositing.
Design decisions live in the spec JSON, produced by designer agents.

Usage:
  python3 tools/assemble_map.py tools/specs/garden_spec.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

# ── Tileset configurations ──────────────────────────────────────────

TILESETS = {
    "basicplains": {
        "source": "client/assets/images/tilesets/sources/BasicPlains-ALL.png",
        "scaled_out": "client/assets/images/tilesets/basicplains_64.png",
        "cols": 23,
        "src_tile": 16,
        "scale": 4,
    },
    "beach_caves": {
        "source": "client/assets/images/tilesets/sources/Beach-and-caves-ALL.png",
        "scaled_out": "client/assets/images/tilesets/beach_caves_64.png",
        "cols": 15,
        "src_tile": 16,
        "scale": 4,
    },
}

TILE_SIZE = 64  # output tile size (16px source × 4 scale)


# ── Helpers ─────────────────────────────────────────────────────────

def get_project_root() -> Path:
    return Path(__file__).resolve().parent.parent


def load_spec(path: str) -> dict:
    try:
        with open(path) as f:
            return json.load(f)
    except FileNotFoundError:
        sys.exit(f"ERROR: spec file not found: {path}")
    except json.JSONDecodeError as e:
        sys.exit(f"ERROR: invalid JSON in {path}: {e}")


def validate_spec(spec: dict) -> None:
    """Validate spec dimensions match tile data."""
    required = ["zone_name", "tileset", "width", "height", "background_tiles"]
    missing = [k for k in required if k not in spec]
    if missing:
        sys.exit(f"ERROR: spec missing required keys: {', '.join(missing)}")

    w, h = spec["width"], spec["height"]
    bg = spec["background_tiles"]
    if len(bg) != h:
        sys.exit(f"ERROR: background_tiles has {len(bg)} rows, expected {h}")
    for r, row in enumerate(bg):
        if len(row) != w:
            sys.exit(f"ERROR: background_tiles row {r} has {len(row)} cols, expected {w}")

    fg = spec.get("foreground_tiles")
    if fg:
        if len(fg) != h:
            sys.exit(f"ERROR: foreground_tiles has {len(fg)} rows, expected {h}")
        for r, row in enumerate(fg):
            if len(row) != w:
                sys.exit(f"ERROR: foreground_tiles row {r} has {len(row)} cols, expected {w}")

    if spec["tileset"] not in TILESETS:
        sys.exit(
            f"ERROR: unknown tileset '{spec['tileset']}'. "
            f"Available: {', '.join(TILESETS.keys())}"
        )


def load_and_scale_tileset(root: Path, tileset_key: str) -> Image.Image:
    cfg = TILESETS[tileset_key]
    src = root / cfg["source"]
    if not src.exists():
        sys.exit(f"ERROR: tileset not found: {src}")
    img = Image.open(src).convert("RGBA")
    scale = cfg["scale"]
    scaled = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
    scaled.save(root / cfg["scaled_out"])
    return scaled


def extract_tile(tileset: Image.Image, index: int, cols: int) -> Image.Image:
    col = index % cols
    row = index // cols
    x, y = col * TILE_SIZE, row * TILE_SIZE
    if x + TILE_SIZE > tileset.width or y + TILE_SIZE > tileset.height:
        sys.exit(
            f"ERROR: tile index {index} (col={col}, row={row}) exceeds "
            f"tileset bounds ({tileset.width}x{tileset.height})"
        )
    return tileset.crop((x, y, x + TILE_SIZE, y + TILE_SIZE))


# ── Floor plan auto-tiling (cave mode) ──────────────────────────────

def autotile_from_floor_plan(spec: dict) -> list[list[int]]:
    """Generate background_tiles from a floor_plan boolean grid.

    For cave-style maps where wall edges are determined by adjacency.
    The designer specifies the floor shape; the assembler picks edge tiles.

    Spec keys used:
      floor_plan: 2D bool grid (true=floor, false=wall)
      floor_tile: primary floor tile index (default 93)
      floor_accents: [{row, col, tile}] deliberate floor variations
      wall_edges: {top, bottom, left, right, corner_tl/tr/bl/br} tile indices
      decorations: [{row, col, tile}] water/rock/plant overrides on floor cells
    """
    fp = spec["floor_plan"]
    h, w = len(fp), len(fp[0])
    floor_tile = spec.get("floor_tile", 93)
    edges = spec.get("wall_edges", {
        "top": 75, "bottom": 46, "left": 60, "right": 63,
        "corner_tl": 75, "corner_tr": 76, "corner_bl": 45, "corner_br": 46,
    })

    # Build lookup tables for accents and decorations
    accents = {}
    for a in spec.get("floor_accents", []):
        accents[(a["row"], a["col"])] = a["tile"]
    decos = {}
    for d in spec.get("decorations", []):
        decos[(d["row"], d["col"])] = d["tile"]

    def is_floor(r: int, c: int) -> bool:
        if r < 0 or r >= h or c < 0 or c >= w:
            return False
        return fp[r][c]

    grid = []
    for r in range(h):
        row = []
        for c in range(w):
            if fp[r][c]:
                # Floor cell — check overrides
                if (r, c) in decos:
                    row.append(decos[(r, c)])
                elif (r, c) in accents:
                    row.append(accents[(r, c)])
                else:
                    row.append(floor_tile)
            else:
                # Wall cell — determine edge type from neighbors
                s = is_floor(r + 1, c)  # south
                n = is_floor(r - 1, c)  # north
                e = is_floor(r, c + 1)  # east
                w_ = is_floor(r, c - 1)  # west

                if s and e:
                    row.append(edges["corner_tl"])
                elif s and w_:
                    row.append(edges["corner_tr"])
                elif n and e:
                    row.append(edges["corner_bl"])
                elif n and w_:
                    row.append(edges["corner_br"])
                elif s:
                    row.append(edges["top"])
                elif n:
                    row.append(edges["bottom"])
                elif e:
                    row.append(edges["left"])
                elif w_:
                    row.append(edges["right"])
                else:
                    row.append(-1)  # deep wall, show background color
        grid.append(row)
    return grid


# ── PNG rendering ───────────────────────────────────────────────────

def render_background(spec: dict, tileset: Image.Image, cols: int) -> Image.Image:
    w, h = spec["width"], spec["height"]
    bg_color = tuple(spec.get("background_color", [76, 140, 64, 255]))
    img = Image.new("RGBA", (w * TILE_SIZE, h * TILE_SIZE), bg_color)

    for r, row in enumerate(spec["background_tiles"]):
        for c, idx in enumerate(row):
            if idx < 0:
                continue  # sentinel: let background color show
            tile = extract_tile(tileset, idx, cols)
            img.paste(tile, (c * TILE_SIZE, r * TILE_SIZE), tile)
    return img


def render_foreground(spec: dict, tileset: Image.Image, cols: int) -> Image.Image:
    w, h = spec["width"], spec["height"]
    img = Image.new("RGBA", (w * TILE_SIZE, h * TILE_SIZE), (0, 0, 0, 0))

    fg = spec.get("foreground_tiles")
    if not fg:
        return img

    for r, row in enumerate(fg):
        for c, idx in enumerate(row):
            if idx == 0:
                continue  # 0 = transparent (no foreground tile)
            if idx < 0:
                continue
            tile = extract_tile(tileset, idx, cols)
            img.paste(tile, (c * TILE_SIZE, r * TILE_SIZE), tile)
    return img


# ── Collision / encounter data ──────────────────────────────────────

def build_collision_data(spec: dict) -> list[int]:
    """Build flat collision array from background_tiles + tile_collision_map.

    GID 1 = blocking tile (collision tileset firstgid).
    0 = walkable.
    """
    cmap = spec.get("tile_collision_map", {})
    data = []
    for row in spec["background_tiles"]:
        for idx in row:
            data.append(1 if cmap.get(str(idx), False) else 0)
    return data


def build_encounter_data(
    spec: dict, region: dict, collision: list[int]
) -> list[int]:
    """Build flat encounter array for one encounter region.

    GID 2 = encounter zone (encounter tileset firstgid).
    Only walkable cells within the rect get marked.
    """
    w, h = spec["width"], spec["height"]
    rect = region["rect"]
    data = [0] * (w * h)
    for r in range(rect["top"], rect["bottom"] + 1):
        for c in range(rect["left"], rect["right"] + 1):
            if 0 <= r < h and 0 <= c < w:
                i = r * w + c
                if collision[i] == 0:
                    data[i] = 2
    return data


# ── Tiled JSON generation ──────────────────────────────────────────

def build_tiled_json(spec: dict, collision: list[int]) -> dict:
    w, h = spec["width"], spec["height"]
    ts = TILE_SIZE

    # Auto-incrementing IDs
    _lid = [0]
    _oid = [0]

    def next_layer() -> int:
        _lid[0] += 1
        return _lid[0]

    def next_obj() -> int:
        _oid[0] += 1
        return _oid[0]

    layers = []

    # ── Layer 1: Collision ──────────────────────────────────────────
    layers.append({
        "data": collision,
        "height": h,
        "width": w,
        "id": next_layer(),
        "name": "Collision",
        "opacity": 0.6,
        "type": "tilelayer",
        "visible": False,
        "x": 0,
        "y": 0,
    })

    # ── Layer 2: Encounter (group) ──────────────────────────────────
    enc_group_id = next_layer()
    enc_sublayers = []
    for region in spec.get("encounter_regions", []):
        enc_data = build_encounter_data(spec, region, collision)
        enc_sublayers.append({
            "class": "encounter",
            "data": enc_data,
            "height": h,
            "width": w,
            "id": next_layer(),
            "name": f"Encounter-Area-{region['area_id']}",
            "opacity": 0.57,
            "type": "tilelayer",
            "visible": True,
            "x": 0,
            "y": 0,
            "properties": [
                {"name": "area", "type": "int", "value": region["area_id"]},
                {
                    "name": "tileType",
                    "propertytype": "encounterTileType",
                    "type": "string",
                    "value": region.get("tile_type", "GRASS"),
                },
            ],
        })

    layers.append({
        "id": enc_group_id,
        "name": "Encounter",
        "opacity": 1,
        "type": "group",
        "visible": False,
        "x": 0,
        "y": 0,
        "layers": enc_sublayers,
    })

    # ── Layer 3: NPC (group) ────────────────────────────────────────
    npc_group_id = next_layer()
    npc_sublayers = []
    for i, npc in enumerate(spec.get("npcs", []), 1):
        objects = [{
            "height": 0,
            "width": 0,
            "id": next_obj(),
            "name": "npc",
            "rotation": 0,
            "type": "npc",
            "visible": True,
            "x": npc["col"] * ts,
            "y": npc["row"] * ts,
            "properties": [
                {"name": "id", "type": "int", "value": npc["id"]},
                {
                    "name": "movement_pattern",
                    "propertytype": "npc_movement",
                    "type": "string",
                    "value": npc.get("pattern", "IDLE"),
                },
            ],
        }]
        # Add path points if NPC has a movement path
        for pt in npc.get("path", []):
            objects.append({
                "height": 0,
                "width": 0,
                "id": next_obj(),
                "name": str(pt["index"]),
                "rotation": 0,
                "type": "npc_path",
                "visible": True,
                "x": pt["col"] * ts,
                "y": pt["row"] * ts,
            })

        npc_sublayers.append({
            "draworder": "topdown",
            "id": next_layer(),
            "name": f"NPC{i}",
            "opacity": 1,
            "type": "objectgroup",
            "visible": True,
            "x": 0,
            "y": 0,
            "objects": objects,
        })

    layers.append({
        "id": npc_group_id,
        "name": "NPC",
        "opacity": 1,
        "type": "group",
        "visible": False,
        "x": 0,
        "y": 0,
        "layers": npc_sublayers,
    })

    # ── Layer 4: Scene-Transitions ──────────────────────────────────
    trans_objects = []
    for t in spec.get("transitions", []):
        trans_objects.append({
            "height": t["height_tiles"] * ts,
            "width": t["width_tiles"] * ts,
            "id": next_obj(),
            "name": "",
            "rotation": 0,
            "type": "entrance",
            "visible": True,
            "x": t["col"] * ts,
            "y": (t["row"] + t["height_tiles"]) * ts,
            "properties": [
                {"name": "connects_to", "type": "string",
                 "value": t["connects_to"]},
                {"name": "entrance_id", "type": "string",
                 "value": t["entrance_id"]},
                {"name": "is_building", "type": "bool",
                 "value": t.get("is_building", False)},
            ],
        })

    layers.append({
        "draworder": "topdown",
        "id": next_layer(),
        "name": "Scene-Transitions",
        "opacity": 1,
        "type": "objectgroup",
        "visible": False,
        "x": 0,
        "y": 0,
        "objects": trans_objects,
    })

    # ── Layer 5: Camera-Bounds ──────────────────────────────────────
    cam_objects = []
    for cam in spec.get("camera_bounds", []):
        cam_objects.append({
            "height": cam["height_tiles"] * ts,
            "width": cam["width_tiles"] * ts,
            "id": next_obj(),
            "name": "",
            "rotation": 0,
            "type": "cameraBounds",
            "visible": True,
            "x": cam.get("x", 0),
            "y": cam.get("y", 0),
            "properties": [
                {"name": "id", "type": "int", "value": cam["id"]},
            ],
        })

    layers.append({
        "draworder": "topdown",
        "id": next_layer(),
        "name": "Camera-Bounds",
        "opacity": 0.31,
        "type": "objectgroup",
        "visible": True,
        "x": 0,
        "y": 0,
        "objects": cam_objects,
    })

    # ── Layer 6: Area-Metadata ──────────────────────────────────────
    meta = spec.get("area_metadata", {})
    layers.append({
        "draworder": "topdown",
        "id": next_layer(),
        "name": "Area-Metadata",
        "opacity": 1,
        "type": "objectgroup",
        "visible": False,
        "x": 0,
        "y": 0,
        "objects": [{
            "height": ts,
            "width": ts,
            "id": next_obj(),
            "name": "",
            "rotation": 0,
            "type": "area_metadata",
            "visible": True,
            "x": (w // 2) * ts,
            "y": (h // 2) * ts,
            "properties": [
                {"name": "faint_location", "type": "string",
                 "value": meta.get("faint_location", "building_1")},
                {"name": "id", "type": "int",
                 "value": meta.get("id", 0)},
            ],
        }],
    })

    # ── Top-level map ───────────────────────────────────────────────
    return {
        "compressionlevel": -1,
        "height": h,
        "width": w,
        "infinite": False,
        "orientation": "orthogonal",
        "renderorder": "right-down",
        "tiledversion": "1.10.0",
        "tileheight": ts,
        "tilewidth": ts,
        "type": "map",
        "version": "1.10",
        "nextlayerid": _lid[0] + 1,
        "nextobjectid": _oid[0] + 1,
        "layers": layers,
        "tilesets": [
            {
                "columns": 1,
                "firstgid": 1,
                "image": "season-2-initial-assets/tiled/assets/collision.png",
                "imageheight": 64,
                "imagewidth": 64,
                "margin": 0,
                "spacing": 0,
                "name": "collision",
                "tilecount": 1,
                "tileheight": 64,
                "tilewidth": 64,
            },
            {
                "columns": 1,
                "firstgid": 2,
                "image": "season-2-initial-assets/tiled/assets/encounter.png",
                "imageheight": 64,
                "imagewidth": 64,
                "margin": 0,
                "spacing": 0,
                "name": "encounter",
                "tilecount": 1,
                "tileheight": 64,
                "tilewidth": 64,
            },
        ],
    }


# ── Main ────────────────────────────────────────────────────────────

def main():
    if len(sys.argv) < 2:
        sys.exit("Usage: python3 tools/assemble_map.py <spec.json>")

    spec_path = sys.argv[1]
    spec = load_spec(spec_path)

    # Auto-tile from floor plan if present (cave mode)
    if "floor_plan" in spec and "background_tiles" not in spec:
        spec["background_tiles"] = autotile_from_floor_plan(spec)

    validate_spec(spec)
    root = get_project_root()

    zone = spec["zone_name"]
    tileset_key = spec["tileset"]
    cols = TILESETS[tileset_key]["cols"]

    print(f"Assembling zone: {zone}")
    print(f"  Tileset: {tileset_key} ({cols} cols)")
    print(f"  Grid: {spec['width']}x{spec['height']}")

    # Load and scale tileset
    scaled = load_and_scale_tileset(root, tileset_key)

    # Render PNGs
    bg = render_background(spec, scaled, cols)
    fg = render_foreground(spec, scaled, cols)

    map_dir = root / "client/assets/images/monster-tamer/map"
    bg_path = map_dir / f"{zone}_level_background.png"
    fg_path = map_dir / f"{zone}_level_foreground.png"
    bg.save(bg_path)
    fg.save(fg_path)
    print(f"  Background: {bg_path}")
    print(f"  Foreground: {fg_path}")

    # Build collision data and Tiled JSON
    collision = build_collision_data(spec)
    tiled = build_tiled_json(spec, collision)

    json_path = root / f"client/assets/data/{zone}.json"
    with open(json_path, "w") as f:
        json.dump(tiled, f, indent=1)
    print(f"  Tiled JSON: {json_path}")

    # Summary (read encounter counts from already-built JSON layers)
    total = len(collision)
    coll_count = sum(1 for v in collision if v == 1)
    enc_count = 0
    for layer in tiled["layers"]:
        if layer.get("type") == "group" and layer.get("name") == "Encounter":
            for sublayer in layer.get("layers", []):
                enc_count += sum(1 for v in sublayer["data"] if v == 2)
    print(f"  Collision: {coll_count}/{total} tiles blocked")
    print(f"  Encounter: {enc_count}/{total} tiles active")
    print(f"  NPCs: {len(spec.get('npcs', []))}")
    print(f"  Transitions: {len(spec.get('transitions', []))}")
    print("Done.")


if __name__ == "__main__":
    main()
