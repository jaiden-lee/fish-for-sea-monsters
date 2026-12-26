"""Prints studio_finish_layers.luau with the numbers of ready.json filled in, ready for execute_luau.

    python finish_layers.py FOLDER/Ready/ready.json > <temp folder>/finish.luau
"""
import json, os, sys
r = json.load(open(sys.argv[1], encoding="utf-8")); rows = []; HERE = os.path.dirname(os.path.abspath(__file__)); scales = {x["key"]: x["scale"] for x in json.load(open(os.path.join(HERE, "..", "maps", "layers", "layers.json"), encoding="utf-8"))["layers"]}; numbers = lambda v: "{" + ",".join(f"{x:g}" if abs(x) < 1 else f"{round(x, 3):.10g}" for x in v) + "}"
for name, d in r["layers"].items():
    anchor = d["boxes"][name + "-Scene-Still-1"][0]; check = [0] * 6
    for part, (at, size) in d["boxes"].items():
        w = 0
        for c in part.encode(): w = (w * 31 + c) % 1009
        for i, x in enumerate([a - b for a, b in zip(at, anchor)] + size): check[i] += x * (w % 7 + 1)
    rays = ",".join(f'{{name="{q["name"]}",tag="{q["tag"]}",size={numbers(q["size"])},color="{q["color"]}",clear={q["clear"]},together={q["together"] or "nil"},at={numbers(q["at"])}}}' for q in d["rays"])
    rows.append(f'["{name}"]={{top={d["top"]},height={d["top"] - d["bottom"]},scale={scales[name.split("_")[1]]},anchor={numbers(anchor)},count={len(d["boxes"])},check={numbers(check)},rays={{{rays}}}}}')
code = open(os.path.join(HERE, "studio_finish_layers.luau"), encoding="utf-8").read()
assert code.count("local LAYERS = {}") == 1; print(code.replace("local LAYERS = {}", "local LAYERS = {\n" + ",\n".join(rows) + "}"))
