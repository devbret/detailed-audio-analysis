import json
import os
import shutil

from .config import DATA_DIR, SCHEMA_VERSION
from .labels import slugify


def save_track(track_id, filename, meta, features):
    track_dir = os.path.join(DATA_DIR, track_id)
    if os.path.isdir(track_dir):
        shutil.rmtree(track_dir)
    os.makedirs(track_dir)
    for name, payload in features.items():
        with open(os.path.join(track_dir, f"{name}.json"), "w") as f:
            json.dump(payload, f, separators=(",", ":"), allow_nan=False)
    entry = {"id": track_id, "file": filename, **meta, "features": {}}
    for name, payload in features.items():
        info = {"kind": payload["kind"]}
        if payload["kind"] == "matrix":
            info["rows"] = len(payload["rows"])
        entry["features"][name] = info
    return entry


def previous_track_ids():
    path = os.path.join(DATA_DIR, "index.json")
    if not os.path.exists(path):
        return set()
    try:
        with open(path) as f:
            return {t["id"] for t in json.load(f).get("tracks", [])}
    except (OSError, ValueError, KeyError, TypeError):
        return set()


def save_index(entries):
    os.makedirs(DATA_DIR, exist_ok=True)
    current = {t["id"] for t in entries}
    for stale in previous_track_ids() - current:
        shutil.rmtree(os.path.join(DATA_DIR, stale), ignore_errors=True)
    index = {"schema_version": SCHEMA_VERSION, "tracks": sorted(entries, key=lambda t: t["file"].lower())}
    with open(os.path.join(DATA_DIR, "index.json"), "w") as f:
        json.dump(index, f, indent=2)


def assign_ids(files):
    ids = {}
    for filename in files:
        base = slugify(filename)
        track_id = base
        n = 2
        while track_id in ids.values():
            track_id = f"{base}-{n}"
            n += 1
        ids[filename] = track_id
    return ids