from collections.abc import Sequence
from typing import overload


@overload
def levenshtein(
    source: Sequence[object],
    target: Sequence[object],
    *,
    insert_cost: int = 1,
    delete_cost: int = 1,
    substitute_cost: int = 1,
    max_distance: int | None = None,
) -> int: ...
@overload
def levenshtein(
    source: Sequence[object],
    target: Sequence[object],
    *,
    insert_cost: float = 1,
    delete_cost: float = 1,
    substitute_cost: float = 1,
    max_distance: float | None = None,
) -> float: ...


def levenshtein(
    source,
    target,
    *,
    insert_cost=1,
    delete_cost=1,
    substitute_cost=1,
    max_distance=None,
):
    """Return the cost of turning ``source`` into ``target``.

    ``source`` and ``target`` are any sequences: strings, or lists of tokens.
    Elements are compared with ``==``.

    Each edit has its own cost. All costs must be non-negative.

    - ``insert_cost``: add an element to ``source``.
    - ``delete_cost``: remove an element from ``source``.
    - ``substitute_cost``: replace an element of ``source``.

    If ``max_distance`` is set and the distance exceeds it, return
    ``max_distance + 1``. The search stops as soon as this is certain.

    >>> levenshtein("kitten", "sitting")
    3
    >>> levenshtein("kitten", "sitting", substitute_cost=2)
    5
    >>> levenshtein("cat", "cats", insert_cost=5)
    5
    >>> levenshtein("kitten", "sitting", max_distance=2)
    3
    """
    costs = {
        "insert_cost": insert_cost,
        "delete_cost": delete_cost,
        "substitute_cost": substitute_cost,
    }
    for name, cost in costs.items():
        if cost < 0:
            raise ValueError(f"{name} must be non-negative, got {cost}")
    if max_distance is not None and max_distance < 0:
        raise ValueError(f"max_distance must be non-negative, got {max_distance}")

    # A common prefix or suffix never adds cost, so drop it.
    lo, hi_s, hi_t = 0, len(source), len(target)
    while lo < hi_s and lo < hi_t and source[lo] == target[lo]:
        lo += 1
    while hi_s > lo and hi_t > lo and source[hi_s - 1] == target[hi_t - 1]:
        hi_s -= 1
        hi_t -= 1
    a, b = source[lo:hi_s], target[lo:hi_t]
    ins, dele, sub = insert_cost, delete_cost, substitute_cost

    # Keep the shorter sequence as columns for O(min(m, n)) memory.
    # Reversing direction swaps the roles of insert and delete.
    if len(a) < len(b):
        a, b, ins, dele = b, a, dele, ins

    # At least len(a) - len(b) deletions are needed.
    if max_distance is not None and (len(a) - len(b)) * dele > max_distance:
        return max_distance + 1

    prev = [j * ins for j in range(len(b) + 1)]
    for i, x in enumerate(a, 1):
        cur = [i * dele]
        for j, y in enumerate(b):
            cur.append(
                min(
                    prev[j + 1] + dele,
                    cur[j] + ins,
                    prev[j] if x == y else prev[j] + sub,
                )
            )
        # Every later row builds on this one with non-negative costs,
        # so its minimum is a lower bound on the result.
        if max_distance is not None and min(cur) > max_distance:
            return max_distance + 1
        prev = cur

    dist = prev[-1]
    if max_distance is not None and dist > max_distance:
        return max_distance + 1
    return dist
