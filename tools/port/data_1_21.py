"""The data files' formats for Minecraft 1.21.1 (PORT_PLAN.md, stage 1a). Run from the project folder:
    python tools/port/data_1_21.py
Rewrites src/main/resources/data in place (and is safe to run twice):
  - recipes: a crafting result's "item" is "id"; a smelting/blasting/smoking/campfire result is an object {"id": ...}.
  - advancements: an icon's "item" is "id".
  - loot tables: "minecraft:looting_enchant" is "minecraft:enchanted_count_increase" (with the looting enchantment);
    an item predicate's "enchantments" list moves to "predicates": {"minecraft:enchantments": [...]}, each entry's
    "enchantment" becoming "enchantments".
  - worldgen and dimension types: int/float providers (uniform...) no longer wrap their bounds in "value"; a
    dust_color_transition particle's keys are from_color / to_color.
  - block models: NeoForge reads "neoforge_data" (the full-bright glow) per face, not per element ("forge_data" breaks the model).
The Python generators that write these files (tools/terrain/block_data.py and others) must write the new format too.
"""
import io, json, os

ROOT = os.path.join("src", "main", "resources", "data")
COOKING = {"minecraft:smelting", "minecraft:blasting", "minecraft:smoking", "minecraft:campfire_cooking"}


def fix_item_predicate(p):
    if isinstance(p, dict) and "enchantments" in p and isinstance(p["enchantments"], list):
        ench = []
        for e in p.pop("enchantments"):
            e = dict(e)
            if "enchantment" in e:
                e["enchantments"] = e.pop("enchantment")
            ench.append(e)
        p.setdefault("predicates", {})["minecraft:enchantments"] = ench
    return p


def walk(o):
    if isinstance(o, dict):
        if o.get("function") == "minecraft:looting_enchant":
            o["function"] = "minecraft:enchanted_count_increase"
            o.setdefault("enchantment", "minecraft:looting")
        if o.get("condition") == "minecraft:match_tool" and "predicate" in o:
            fix_item_predicate(o["predicate"])
        for v in o.values():
            walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)


PROVIDERS = {"minecraft:uniform", "minecraft:biased_to_bottom", "minecraft:very_biased_to_bottom",
             "minecraft:trapezoid", "minecraft:clamped_normal"}


def worldgen(o):
    """1.21's int/float providers and dust transition particles, in place, anywhere in a worldgen JSON."""
    if isinstance(o, dict):
        if o.get("type") in PROVIDERS and isinstance(o.get("value"), dict):
            inner = o.pop("value")
            o.update(inner)
        if "fromColor" in o:
            o["from_color"] = o.pop("fromColor")
        if "toColor" in o:
            o["to_color"] = o.pop("toColor")
        for v in list(o.values()):
            worldgen(v)
    elif isinstance(o, list):
        for v in o:
            worldgen(v)
    return o


def model(o):
    """NeoForge 1.21.1 reads the full-bright glow per face as "neoforge_data", and refuses the whole model (the
    purple and black box) if a face still says "forge_data": copy an element's onto each of its faces, under the new
    name."""
    for el in o.get("elements", []) if isinstance(o, dict) else []:
        fd = el.pop("forge_data", None) or el.pop("neoforge_data", None)
        for face in el.get("faces", {}).values():
            old = face.pop("forge_data", None)
            if old is not None:
                face.setdefault("neoforge_data", old)
            if fd is not None:
                face.setdefault("neoforge_data", dict(fd))
    return o


def convert(data, kind):
    """Brings one data file's JSON (kind: recipe, advancement or loot_table) to 1.21's format, in place."""
    if kind == "worldgen":
        return worldgen(data)
    if kind == "model":
        return model(data)
    if kind == "recipe":
        r = data.get("result")
        if data.get("type") in COOKING and isinstance(r, str):
            data["result"] = {"id": r}
        elif isinstance(r, dict) and "item" in r:
            r["id"] = r.pop("item")
    elif kind == "advancement":
        icon = data.get("display", {}).get("icon")
        if isinstance(icon, dict) and "item" in icon:
            icon["id"] = icon.pop("item")
    walk(data)
    return data


def fix(path, kind):
    raw = io.open(path, encoding="utf-8").read()
    data = json.loads(raw)
    before = json.dumps(data, sort_keys=True)
    convert(data, kind)
    if json.dumps(data, sort_keys=True) != before:
        indent = 2 if raw.startswith("{\n  ") or raw.startswith("{\r\n  ") else 2
        io.open(path, "w", encoding="utf-8", newline="\n").write(json.dumps(data, indent=indent) + "\n")
        return 1
    return 0


def main():
    n = {"recipe": 0, "advancement": 0, "loot_table": 0}
    for ns in os.listdir(ROOT):
        for kind in n:
            base = os.path.join(ROOT, ns, kind)
            for d, _, fs in os.walk(base):
                for f in fs:
                    if f.endswith(".json"):
                        n[kind] += fix(os.path.join(d, f), kind)
    for base, kind in ((os.path.join(ROOT, "dross", "worldgen"), "worldgen"),
                       (os.path.join(ROOT, "dross", "dimension_type"), "worldgen"),
                       (os.path.join(ROOT, "dross", "dimension"), "worldgen"),
                       (os.path.join("src", "main", "resources", "assets", "dross", "models"), "model")):
        n.setdefault(kind, 0)
        for d, _, fs in os.walk(base):
            for f in fs:
                if f.endswith(".json"):
                    n[kind] += fix(os.path.join(d, f), kind)
    print("changed", n)


if __name__ == "__main__":
    main()
