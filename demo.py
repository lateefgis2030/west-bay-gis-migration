"""Synthetic identity and change detection exercise. No database access."""
from collections import Counter
from dataclasses import dataclass, replace
from uuid import uuid4


@dataclass(frozen=True)
class Asset:
    asset_id: str
    gid: str
    xy: tuple
    condition: str
    original_gid: str = None


def migrate(target, submission):
    """Build a candidate inventory. Reject collisions before returning it."""
    candidate = dict(target)
    ids = {a.gid for a in target.values()}
    if len(ids) != len(target) or any(k != a.asset_id for k, a in target.items()):
        raise ValueError("Invalid target identity")
    seen = set()
    counts = Counter()
    for row in submission:
        key = row.asset_id
        if not key or key in seen:
            raise ValueError("Missing or duplicate Asset Tab ID")
        seen.add(key)
        if key not in target:
            if row.original_gid is not None:
                raise ValueError("Unknown existing asset")
            new_id = str(uuid4())
            if new_id in ids:
                raise ValueError("GlobalID collision")
            ids.add(new_id)
            candidate[key] = replace(row, gid=new_id)
            counts["insert"] += 1
            continue
        old = target[key]
        if old.gid != row.original_gid:
            raise ValueError("Original GlobalID mismatch")
        moved = row.xy != old.xy
        edited = row.condition != old.condition
        action = {(True, True): "both", (True, False): "geometry",
                  (False, True): "attribute", (False, False): "skip"}[moved, edited]
        counts[action] += 1
        if moved or edited:
            candidate[key] = replace(old, xy=row.xy, condition=row.condition)
    counts["protect"] = len(target.keys() - seen)
    return candidate, counts


def fixture():
    target, submission = {}, []
    for i in range(1, 1101):
        key = f"DEMO-{i:06d}"
        a = Asset(key, str(uuid4()), (i, 0), "Good")
        if i <= 1000:
            target[key] = a
        if i <= 750:
            moved = i <= 200 or 450 < i <= 600
            submission.append(replace(a, gid=str(uuid4()), original_gid=a.gid,
                                      xy=(i, int(moved)),
                                      condition="Fair" if 200 < i <= 600 else "Good"))
        elif i > 1000:
            submission.append(a)
    return target, submission


if __name__ == "__main__":
    baseline, incoming = fixture()
    result, actions = migrate(baseline, incoming)
    print(dict(actions))
    preserved = sum(result[k].gid == a.gid for k, a in baseline.items())
    print(f"{len(result)} final assets | {preserved} original ID pairs preserved")
