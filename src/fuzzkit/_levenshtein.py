from collections.abc import Sequence
from typing import overload


@overload
def levenshtein(
    a: Sequence[object],
    b: Sequence[object],
    *,
    weights: tuple[int, int, int] = (1, 1, 1),
    max_distance: int | None = None,
) -> int: ...
@overload
def levenshtein(
    a: Sequence[object],
    b: Sequence[object],
    *,
    weights: tuple[float, float, float],
    max_distance: float | None = None,
) -> float: ...


def levenshtein(a, b, *, weights=(1, 1, 1), max_distance=None):
    """Return the cost of turning ``a`` into ``b`` by inserts, deletes, and substitutions.

    ``a`` and ``b`` are any sequences: strings, or lists of tokens. Elements are
    compared with ``==``.

    ``weights`` is ``(insert, delete, substitute)``. All must be non-negative.

    If ``max_distance`` is set and the distance exceeds it, return
    ``max_distance + 1``. The search stops as soon as this is certain.

    >>> levenshtein("kitten", "sitting")
    3
    >>> levenshtein("kitten", "sitting", weights=(1, 1, 2))
    5
    >>> levenshtein("kitten", "sitting", max_distance=2)
    3
    """
    ins, dele, sub = weights
    if min(weights) < 0:
        raise ValueError(f"weights must be non-negative, got {weights}")
    if max_distance is not None and max_distance < 0:
        raise ValueError(f"max_distance must be non-negative, got {max_distance}")

    # A common prefix or suffix never adds cost, so drop it.
    lo, hi_a, hi_b = 0, len(a), len(b)
    while lo < hi_a and lo < hi_b and a[lo] == b[lo]:
        lo += 1
    while hi_a > lo and hi_b > lo and a[hi_a - 1] == b[hi_b - 1]:
        hi_a -= 1
        hi_b -= 1
    a, b = a[lo:hi_a], b[lo:hi_b]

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
