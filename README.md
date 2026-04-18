# dotroute

`dotroute` is a tiny Python library for reading and writing nested `dict` / `list` data with dot-and-bracket paths.

It is aimed at the boring but common jobs around JSON-like payloads:

- read deeply nested values with a single path
- create missing intermediate containers while writing
- remove values safely
- flatten nested structures into a path map
- rebuild nested structures from flattened data

## Why this package

A lot of projects need lightweight path traversal, but the full-featured object-query libraries can be overkill. `dotroute` keeps the API intentionally small and dependency-free.

## Installation

```bash
pip install dotroute
```

## Quick start

```python
from dotroute import get, set_, delete, flatten, unflatten

payload = {}
set_(payload, "users[0].profile.name", "Ada")

assert get(payload, "users[0].profile.name") == "Ada"

flat = flatten(payload)
assert flat == {"users[0].profile.name": "Ada"}

rebuilt = unflatten(flat)
assert rebuilt == payload

delete(payload, "users[0].profile.name")
```

## Path syntax

### Object traversal

```python
get(payload, "user.profile.name")
```

### List traversal

```python
get(payload, "users[0].name")
```

### Escaping dots in key names

```python
payload = {"meta.version": {"current": 1}}
get(payload, r"meta\.version.current")
```

## API

### `parse_path(path: str) -> list[str | int]`
Parses a path string into tokens.

### `get(data, path, default=MISSING)`
Returns the value at `path`. Raises `KeyError` if missing and no default is provided.

### `exists(data, path) -> bool`
Returns `True` when the path exists.

### `set_(data, path, value)`
Writes a value in-place and creates missing intermediate `dict` / `list` containers.

### `delete(data, path)`
Deletes a value at the given path. Raises `KeyError` when the path is missing.

### `flatten(data, keep_empty=False) -> dict[str, Any]`
Converts nested data into a flat mapping.

Example:

```python
flatten({"users": [{"name": "Ada"}]})
# {"users[0].name": "Ada"}
```

### `unflatten(flat: dict[str, Any])`
Rebuilds nested data from a flat mapping.

## MVP scope

This release intentionally focuses on plain Python `dict` and `list` containers.

Included:
- dot paths
- numeric list indexes
- escaped dots / brackets / backslashes in key names
- flatten / unflatten helpers

Not included yet:
- slice syntax
- wildcard selection
- custom container adapters
- merge strategies for conflicting flat paths

## Development

```bash
python -m pip install -e . pytest
pytest -q
```

## Release checklist

- [x] MVP path traversal API implemented
- [x] tests for read/write/delete/flatten/unflatten
- [x] English README written
- [x] GitHub Actions CI prepared
- [ ] PyPI publishing metadata beyond minimal package fields

## License

MIT
