import random

import pytest

from fuzzkit import levenshtein


def reference(a, b, ins=1, dele=1, sub=1):
    """Full-matrix Wagner-Fischer, no shortcuts."""
    d = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) + 1):
        d[i][0] = i * dele
    for j in range(len(b) + 1):
        d[0][j] = j * ins
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            d[i][j] = min(
                d[i - 1][j] + dele,
                d[i][j - 1] + ins,
                d[i - 1][j - 1] + (0 if a[i - 1] == b[j - 1] else sub),
            )
    return d[-1][-1]


@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        ("", "", 0),
        ("abc", "", 3),
        ("", "abc", 3),
        ("abc", "abc", 0),
        ("kitten", "sitting", 3),
        ("flaw", "lawn", 2),
        ("intention", "execution", 5),
        ("café", "cafe", 1),
        (["the", "cat", "sat"], ["the", "dog", "sat"], 1),
        ((1, 2, 3), (3, 2, 1), 2),
    ],
)
def test_unit_weights(a, b, expected):
    assert levenshtein(a, b) == expected
    assert levenshtein(b, a) == expected


@pytest.mark.parametrize(
    ("a", "b", "weights", "expected"),
    [
        ("a", "ab", (2, 1, 1), 2),  # one insert
        ("ab", "a", (2, 1, 1), 1),  # one delete
        ("abc", "abcdef", (2, 1, 1), 6),  # longer target: inserts
        ("abcdef", "abc", (2, 1, 1), 3),  # longer source: deletes
        ("a", "b", (1, 1, 3), 2),  # delete + insert beats substitute
        ("a", "b", (1, 1, 0), 0),  # free substitution
        ("kitten", "sitting", (1, 1, 2), 5),
        ("ab", "cd", (0.5, 0.5, 1.5), 2.0),
    ],
)
def test_weights(a, b, weights, expected):
    assert levenshtein(a, b, weights=weights) == expected


@pytest.mark.parametrize(
    ("a", "b", "max_distance", "expected"),
    [
        ("kitten", "sitting", 3, 3),
        ("kitten", "sitting", 2, 3),
        ("kitten", "sitting", 0, 1),
        ("a", "bbbbbbbb", 1, 2),  # length gap rejects early
        ("abc", "abc", 0, 0),
    ],
)
def test_max_distance(a, b, max_distance, expected):
    assert levenshtein(a, b, max_distance=max_distance) == expected


@pytest.mark.parametrize(
    "kwargs",
    [{"weights": (-1, 1, 1)}, {"weights": (1, 1, -0.5)}, {"max_distance": -1}],
)
def test_invalid_args(kwargs):
    with pytest.raises(ValueError):
        levenshtein("a", "b", **kwargs)


def test_matches_reference_on_random_inputs():
    rng = random.Random(0)
    for _ in range(2000):
        a = "".join(rng.choices("abc", k=rng.randint(0, 9)))
        b = "".join(rng.choices("abc", k=rng.randint(0, 9)))
        w = tuple(rng.randint(0, 3) for _ in range(3))
        md = rng.choice([None, *range(6)])
        want = reference(a, b, *w)
        if md is not None and want > md:
            want = md + 1
        assert levenshtein(a, b, weights=w, max_distance=md) == want, (a, b, w, md)
