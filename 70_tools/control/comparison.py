"""Within-condition Pareto comparisons. Every listed objective is minimized."""
import math
from collections import defaultdict


def dominates(left, right):
    """Strict Pareto dominance. Equal points remain tied."""
    pairs = tuple(zip(left, right, strict=True))
    if not pairs or any(not math.isfinite(x) for pair in pairs for x in pair):
        raise ValueError("Expected equally sized finite objectives")
    return all(a <= b for a, b in pairs) and any(a < b for a, b in pairs)


def compare(rows, *, group_by, objectives, status="dynamics_status", evaluated="EVALUATED"):
    """Return lists of case IDs per group, excluding unevaluated cases explicitly.

    The caller defines the matching conditions, eligibility status and units.
    An evaluated case can be unsafe. Screen constraints separately.
    """
    if isinstance(group_by, str) or isinstance(objectives, str):
        raise TypeError("Use sequences of field names")
    group_by, objectives = tuple(group_by), tuple(objectives)
    fields = group_by + objectives + ("case_id", status)
    if (not group_by or not objectives or len(set(fields)) != len(fields)
            or not all(fields) or not str(evaluated).strip()):
        raise ValueError("Choose distinct group, identifier, status and objective fields")
    groups = defaultdict(dict)
    excluded = defaultdict(list)
    for row in rows:
        key = tuple(row[field] for field in group_by)
        case = row["case_id"]
        if any(x is None or not str(x).strip()
               or (isinstance(x, float) and not math.isfinite(x))
               for x in (*key, case, row[status])):
            raise ValueError("Missing group, status or case ID")
        if case in groups[key] or case in excluded[key]:
            raise ValueError(f"Duplicate case in the same group: {case}")
        if row[status] != evaluated:
            excluded[key].append(case)
            continue
        values = tuple(float(row[name]) for name in objectives)
        if not all(map(math.isfinite, values)):
            raise ValueError(f"Nonfinite objective for {case}")
        groups[key][case] = values
    result = {}
    for key, cases in groups.items():
        front, dominated = [], []
        for name, point in cases.items():
            beaten = any(dominates(other, point) for other in cases.values())
            (dominated if beaten else front).append(name)
        result[key] = dict(front=front, dominated=dominated, excluded=excluded[key])
    return result
