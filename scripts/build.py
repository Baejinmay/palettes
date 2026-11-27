#!/usr/bin/env python3
import json
import os
import re
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "palettes")
ZIPS = os.path.join(ROOT, "zips")


def natural(s):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]


def scan(folder, rel=""):
    node = {"name": os.path.basename(folder), "files": [], "folders": []}
    for entry in sorted(os.listdir(folder), key=natural):
        full = os.path.join(folder, entry)
        path = f"{rel}/{entry}" if rel else entry
        if os.path.isdir(full) and not entry.startswith("."):
            child = scan(full, path)
            if child["files"] or child["folders"]:
                node["folders"].append(child)
        elif entry.lower().endswith(".png"):
            node["files"].append({"name": os.path.splitext(entry)[0], "path": "palettes/" + path})
    return node


def count(node):
    return len(node["files"]) + sum(count(c) for c in node["folders"])


tree = scan(SRC)
os.makedirs(ZIPS, exist_ok=True)
for char in tree["folders"]:
    char["zip"] = f"zips/{char['name']}.zip"
    char["count"] = count(char)
    with zipfile.ZipFile(os.path.join(ROOT, char["zip"]), "w") as z:
        for dirpath, _, files in os.walk(os.path.join(SRC, char["name"])):
            for fn in files:
                if fn.lower().endswith(".png"):
                    full = os.path.join(dirpath, fn)
                    z.write(full, os.path.relpath(full, SRC))

with open(os.path.join(ROOT, "manifest.json"), "w") as f:
    json.dump({"characters": tree["folders"]}, f)
print(f"Indexed {count(tree)} palettes.")
