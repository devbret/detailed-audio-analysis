import os
import re


def hz_label(hz):
    return f"{hz / 1000:.3g}k" if hz >= 1000 else f"{hz:g}"


def contrast_labels(sr, fmin=200.0, n_bands=6):
    edges = [0.0] + [fmin * 2.0**i for i in range(n_bands + 1)]
    edges[-1] = min(edges[-1], sr / 2)
    return [f"{hz_label(lo)}-{hz_label(hi)}" for lo, hi in zip(edges[:-1], edges[1:])]


def slugify(name):
    stem = os.path.splitext(name)[0].lower()
    return re.sub(r"[^a-z0-9]+", "-", stem).strip("-") or "track"