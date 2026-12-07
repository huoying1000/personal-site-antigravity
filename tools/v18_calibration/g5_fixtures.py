"""G5 checker (A1 §2.6) and its self-proof samples: one good GLB, two bad ones.

Rules the checker decides (each one can be read straight off the GLB JSON):
  R1 every static mesh primitive carries a second UV set (TEXCOORD_1) for its lightmap;
  R2 realtime lights are at most 1 directional (the window light) + 1 spot (the lamp, penumbra >= 0.6);
     no point lights, nothing else;
  R3 only dynamic objects (extras.v18Dynamic) may cast realtime shadows.
This validates the checker itself. Formal baked realms are judged from Gate 20 on.

  python tools/v18_calibration/g5_fixtures.py [--out DIR]      build samples, run checker on each, print the table
  python tools/v18_calibration/g5_fixtures.py --check FILE.glb  checker alone; exit 0 = PASS, 1 = FAIL
"""
import argparse, json, struct, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAX_DIRECTIONAL, MAX_SPOT, MIN_PENUMBRA = 1, 1, 0.6


def build_glb(*, second_uv=True, lights=(), static_casts_shadow=False):
    """A static floor quad (+ optional lightmap UV) and a dynamic card, plus KHR_lights_punctual lights."""
    positions = [(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)]
    uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
    blob = bytearray()
    views, accessors = [], []

    def add(data, ctype, count, kind, extra=None):
        while len(blob) % 4:
            blob.append(0)
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data)})
        blob.extend(data)
        acc = {"bufferView": len(views) - 1, "componentType": ctype, "count": count, "type": kind}
        acc.update(extra or {})
        accessors.append(acc)
        return len(accessors) - 1

    pos = add(b"".join(struct.pack("<3f", *p) for p in positions), 5126, 4, "VEC3",
              {"min": [-1, 0, -1], "max": [1, 0, 1]})
    uv0 = add(b"".join(struct.pack("<2f", *p) for p in uv), 5126, 4, "VEC2")
    uv1 = add(b"".join(struct.pack("<2f", *p) for p in uv), 5126, 4, "VEC2") if second_uv else None
    idx = add(struct.pack("<6H", 0, 1, 2, 0, 2, 3), 5123, 6, "SCALAR")
    static_attrs = {"POSITION": pos, "TEXCOORD_0": uv0, **({"TEXCOORD_1": uv1} if second_uv else {})}
    dynamic_attrs = {"POSITION": pos, "TEXCOORD_0": uv0}
    nodes = [{"name": "floor", "mesh": 0, "extras": {"v18Static": True, "castShadow": static_casts_shadow}},
             {"name": "card", "mesh": 1, "extras": {"v18Dynamic": True, "castShadow": True}}]
    khr = []
    for kind, params in lights:
        entry = {"type": kind, "intensity": 1.0}
        if kind == "spot":
            outer = params.get("outer", 0.9)
            entry["spot"] = {"outerConeAngle": outer, "innerConeAngle": outer * (1 - params["penumbra"])}
        khr.append(entry)
        nodes.append({"name": f"light-{len(khr)}", "extensions": {"KHR_lights_punctual": {"light": len(khr) - 1}}})
    doc = {"asset": {"version": "2.0", "generator": "v18 g5_fixtures"},
           "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}], "nodes": nodes,
           "meshes": [{"primitives": [{"attributes": static_attrs, "indices": idx}]},
                      {"primitives": [{"attributes": dynamic_attrs, "indices": idx}]}],
           "accessors": accessors, "bufferViews": views, "buffers": [{"byteLength": len(blob)}]}
    if khr:
        doc["extensionsUsed"] = ["KHR_lights_punctual"]
        doc["extensions"] = {"KHR_lights_punctual": {"lights": khr}}
    body = json.dumps(doc, separators=(",", ":")).encode()
    body += b" " * (-len(body) % 4)
    blob.extend(b"\0" * (-len(blob) % 4))
    total = 12 + 8 + len(body) + 8 + len(blob)
    return struct.pack("<4sII", b"glTF", 2, total) + struct.pack("<I4s", len(body), b"JSON") + body \
        + struct.pack("<I4s", len(blob), b"BIN\0") + bytes(blob)


def check(path):
    data = Path(path).read_bytes()
    if data[:4] != b"glTF":
        return {"verdict": "FAIL", "failures": ["not a GLB"]}
    length = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20:20 + length])
    failures = []
    for node in doc.get("nodes", []):
        extras = node.get("extras", {})
        if "mesh" in node and extras.get("v18Static"):
            for prim in doc["meshes"][node["mesh"]]["primitives"]:
                if "TEXCOORD_1" not in prim["attributes"]:
                    failures.append(f"R1 static '{node.get('name')}' has no second UV (TEXCOORD_1)")
        if extras.get("castShadow") and not extras.get("v18Dynamic"):
            failures.append(f"R3 static '{node.get('name')}' casts a realtime shadow")
    lights = doc.get("extensions", {}).get("KHR_lights_punctual", {}).get("lights", [])
    count = {k: sum(1 for l in lights if l["type"] == k) for k in ("directional", "spot", "point")}
    if count["point"]:
        failures.append(f"R2 {count['point']} realtime point light(s); only 1 directional + 1 spot allowed")
    if count["directional"] > MAX_DIRECTIONAL:
        failures.append(f"R2 {count['directional']} directional lights > {MAX_DIRECTIONAL}")
    if count["spot"] > MAX_SPOT:
        failures.append(f"R2 {count['spot']} spot lights > {MAX_SPOT}")
    for l in lights:
        if l["type"] == "spot":
            spot = l.get("spot", {})
            outer = spot.get("outerConeAngle", 0.7853981634)
            penumbra = 1 - spot.get("innerConeAngle", 0) / outer
            if penumbra < MIN_PENUMBRA - 1e-9:
                failures.append(f"R2 spot penumbra {penumbra:.2f} < {MIN_PENUMBRA}")
    return {"verdict": "FAIL" if failures else "PASS", "failures": failures, "lights": count}


SAMPLES = {
    "good": (dict(second_uv=True, lights=[("directional", {}), ("spot", {"penumbra": 0.7})]), "PASS"),
    "bad-no-second-uv": (dict(second_uv=False, lights=[("directional", {}), ("spot", {"penumbra": 0.7})]), "FAIL"),
    "bad-too-many-lights": (dict(second_uv=True, lights=[("directional", {}), ("directional", {}), ("point", {}), ("spot", {"penumbra": 0.3})]), "FAIL"),
}


def self_proof(out):
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, (opts, expected) in SAMPLES.items():
        path = out / f"{name}.glb"
        path.write_bytes(build_glb(**opts))
        run = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--check", str(path)], capture_output=True, text=True, encoding="utf8")
        got = check(path)
        rows.append({"sample": path.name, "expected": expected, "actual": got["verdict"], "exitCode": run.returncode,
                     "failures": got["failures"], "lights": got["lights"],
                     "ok": got["verdict"] == expected and run.returncode == (0 if expected == "PASS" else 1)})
    verdict = "PASS" if all(r["ok"] for r in rows) and rows[0]["actual"] == "PASS" and all(r["actual"] == "FAIL" for r in rows[1:]) else "FAIL"
    return {"verdict": verdict, "badVerdict": "FAIL" if all(r["actual"] == "FAIL" for r in rows[1:]) else "PASS", "samples": rows,
            "scope": "checker self-proof only; formal baked realms are judged from Gate 20"}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check")
    ap.add_argument("--out", type=Path, default=ROOT / "交付/V18_视觉验收/19.4a/g5")
    a = ap.parse_args()
    if a.check:
        r = check(a.check)
        print(json.dumps(r, ensure_ascii=False))
        sys.exit(0 if r["verdict"] == "PASS" else 1)
    res = self_proof(a.out)
    (a.out / "g5.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf8")
    for r in res["samples"]:
        print(f"{r['sample']:26} expected={r['expected']} actual={r['actual']} exit={r['exitCode']} {'; '.join(r['failures'])}")
    print("G5 self-proof", res["verdict"])
    sys.exit(0 if res["verdict"] == "PASS" else 1)
