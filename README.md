# fuzzkit

String matching and comparison in pure Python. No dependencies.

## Install

```sh
pip install fuzzkit
```

## Usage

```python
from fuzzkit import levenshtein

levenshtein("kitten", "sitting")  # 3
levenshtein(["the", "cat"], ["the", "dog"])  # 1, works on token lists
levenshtein("kitten", "sitting", weights=(1, 1, 2))  # 5, (insert, delete, substitute)
levenshtein("kitten", "sitting", max_distance=2)  # 3, i.e. max_distance + 1
```

`max_distance` stops the computation once the result is certain to exceed it.
Use it to filter candidates in fuzzy search.

Memory is O(min(m, n)). Time is O(m × n) after a common prefix and suffix are removed.
For large workloads, use [RapidFuzz](https://github.com/rapidfuzz/RapidFuzz).

## Development

```sh
uv run pytest --doctest-modules src tests
uv run ruff check && uv run ruff format --check
```

## Release

1. Bump `__version__` in `src/fuzzkit/__init__.py`.
2. Run the **Release** workflow manually to publish to TestPyPI.
3. Push tag `vX.Y.Z` to publish to PyPI.
