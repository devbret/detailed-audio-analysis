import math

import numpy as np


def finite_list(values, decimals):
    arr = np.round(np.asarray(values, dtype=float), decimals)
    out = arr.tolist()
    if not np.isfinite(arr).all():
        out = [v if math.isfinite(v) else None for v in out]
    return out


def series(values, decimals):
    return {"kind": "series", "values": finite_list(values, decimals)}


def events(times, values=None, decimals=2):
    out = {"kind": "events", "times": finite_list(times, 4)}
    if values is not None:
        out["values"] = finite_list(values, decimals)
    return out


def matrix(rows, decimals, labels=None, values=None, unit=None):
    out = {"kind": "matrix", "rows": [finite_list(r, decimals) for r in rows]}
    if labels is not None:
        out["row_labels"] = list(labels)
    if values is not None:
        out["row_values"] = finite_list(values, 1)
    if unit is not None:
        out["row_unit"] = unit
    return out