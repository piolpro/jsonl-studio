import hashlib
import json
import random
from collections import Counter


def iter_jsonl(path):
    with open(path, encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                yield line_number, json.loads(line), None
            except json.JSONDecodeError as exc:
                yield line_number, None, str(exc)


def canonical(row):
    return json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def stats(path):
    count = 0
    errors = []
    keys = Counter()
    types = {}
    for line_number, row, error in iter_jsonl(path):
        if error:
            errors.append({"line": line_number, "error": error})
            continue
        count += 1
        if isinstance(row, dict):
            keys.update(row.keys())
            for key, value in row.items():
                types.setdefault(key, Counter())[type(value).__name__] += 1
    return {"rows": count, "errors": errors, "keys": dict(keys.most_common()), "types": {k: dict(v) for k, v in types.items()}}


def row_fingerprint(row, keys=None):
    if keys:
        value = {key: row.get(key) if isinstance(row, dict) else None for key in keys}
    else:
        value = row
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def dedupe(rows, keys=None):
    seen = set()
    output = []
    duplicates = 0
    for row in rows:
        fp = row_fingerprint(row, keys)
        if fp in seen:
            duplicates += 1
            continue
        seen.add(fp)
        output.append(row)
    return output, duplicates


def deterministic_sample(rows, count, seed=0):
    rows = list(rows)
    rng = random.Random(seed)
    if count >= len(rows):
        return rows
    indexes = sorted(rng.sample(range(len(rows)), count))
    return [rows[index] for index in indexes]


def project(row, keys):
    if not isinstance(row, dict):
        return row
    return {key: row[key] for key in keys if key in row}


def read_valid_rows(path):
    rows = []
    errors = []
    for line_number, row, error in iter_jsonl(path):
        if error:
            errors.append({"line": line_number, "error": error})
        else:
            rows.append(row)
    return rows, errors


def write_rows(rows, path):
    with open(path, "w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
