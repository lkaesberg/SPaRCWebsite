"""Pick the puzzles for /spatial-reasoning-test/ (8 per level, test split) and write them in a compact form."""
import json, pathlib, collections
ROOT = pathlib.Path(__file__).resolve().parent.parent
PER_LEVEL = 8
rows = [json.loads(l) for l in (ROOT / "puzzle_all_test.jsonl").read_text().splitlines() if l.strip()]

def kinds(p):
    return {v.split("-")[0] if "-" in v else v for r in p["puzzle_array"] for v in r} - {"+", "N", "S", "E"}

def ok(p):
    g = p["grid_size"]
    k = kinds(p)
    # Small enough to draw with a finger, no ylops (the hardest rule to explain), and at least one real rule.
    return max(g["width"], g["height"]) <= 5 and "Y" not in k and k - {".", "G"}

out = {}
for lv in range(1, 6):
    # Order by id, which is random, so the choice does not depend on how models did on a puzzle.
    pool = sorted((p for p in rows if p["difficulty_level"] == lv and ok(p)), key=lambda p: p["id"])
    out[lv] = [{
        "id": p["id"], "w": p["grid_size"]["width"], "h": p["grid_size"]["height"],
        "g": [" ".join(r) for r in p["puzzle_array"]],
        "poly": json.loads(p["polyshapes"]) if p["polyshapes"] else {},
        "sol": ["".join("RLDU"[[(1, 0), (-1, 0), (0, 1), (0, -1)].index((b["x"] - a["x"], b["y"] - a["y"]))]
                for a, b in zip(s["path"], s["path"][1:])) for s in p["solutions"]],
    } for p in pool[:PER_LEVEL]]
    print(lv, len(pool), "->", len(out[lv]), collections.Counter(k for p in pool[:PER_LEVEL] for k in kinds(p)))
f = ROOT / "spatial-reasoning-test" / "boards.json"
f.write_text(json.dumps(out, separators=(",", ":")))
print(f.stat().st_size, "bytes")
