from __future__ import annotations

from typing import Any

MISSING = object()
DELETE = object()


def parse_path(path: str) -> list[str | int]:
    """Parse a path like ``items[0].name`` into tokens."""
    if path == "":
        return []

    tokens: list[str | int] = []
    current: list[str] = []
    i = 0
    just_closed_index = False

    while i < len(path):
        ch = path[i]
        if ch == "\\":
            i += 1
            if i >= len(path):
                raise ValueError("path cannot end with a lone escape")
            current.append(path[i])
            just_closed_index = False
        elif ch == ".":
            if current:
                tokens.append("".join(current))
                current = []
            elif not tokens:
                raise ValueError("path cannot start with '.'")
            elif not just_closed_index:
                raise ValueError("empty path segment is not allowed")
            just_closed_index = False
        elif ch == "[":
            if current:
                tokens.append("".join(current))
                current = []
            end = path.find("]", i)
            if end == -1:
                raise ValueError("unclosed '[' in path")
            raw_index = path[i + 1 : end]
            if not raw_index.isdigit():
                raise ValueError(f"invalid list index: {raw_index!r}")
            tokens.append(int(raw_index))
            i = end
            just_closed_index = True
        else:
            current.append(ch)
            just_closed_index = False
        i += 1

    if current:
        tokens.append("".join(current))

    return tokens


def get(data: Any, path: str, default: Any = MISSING) -> Any:
    current = data
    for segment in parse_path(path):
        try:
            current = current[segment]
        except (KeyError, IndexError, TypeError):
            if default is MISSING:
                raise KeyError(path) from None
            return default
    return current


def exists(data: Any, path: str) -> bool:
    try:
        get(data, path)
        return True
    except KeyError:
        return False


def _ensure_list_size(items: list[Any], index: int) -> None:
    while len(items) <= index:
        items.append(None)


def set_(data: Any, path: str, value: Any) -> Any:
    tokens = parse_path(path)
    if not tokens:
        raise ValueError("path cannot be empty")

    current = data
    for pos, segment in enumerate(tokens[:-1]):
        next_segment = tokens[pos + 1]
        if isinstance(segment, int):
            if not isinstance(current, list):
                raise TypeError(f"expected list at segment {segment!r}")
            _ensure_list_size(current, segment)
            if current[segment] is None:
                current[segment] = [] if isinstance(next_segment, int) else {}
            current = current[segment]
        else:
            if not isinstance(current, dict):
                raise TypeError(f"expected dict at segment {segment!r}")
            if segment not in current or current[segment] is None:
                current[segment] = [] if isinstance(next_segment, int) else {}
            current = current[segment]

    last = tokens[-1]
    if isinstance(last, int):
        if not isinstance(current, list):
            raise TypeError(f"expected list at segment {last!r}")
        _ensure_list_size(current, last)
        current[last] = value
    else:
        if not isinstance(current, dict):
            raise TypeError(f"expected dict at segment {last!r}")
        current[last] = value
    return data


def delete(data: Any, path: str) -> None:
    tokens = parse_path(path)
    if not tokens:
        raise ValueError("path cannot be empty")

    current = data
    for segment in tokens[:-1]:
        try:
            current = current[segment]
        except (KeyError, IndexError, TypeError):
            raise KeyError(path) from None

    last = tokens[-1]
    try:
        del current[last]
    except (KeyError, IndexError, TypeError):
        raise KeyError(path) from None


def flatten(data: Any, *, keep_empty: bool = False) -> dict[str, Any]:
    flat: dict[str, Any] = {}

    def walk(value: Any, prefix: str = "") -> None:
        if isinstance(value, dict):
            if not value and keep_empty and prefix:
                flat[prefix] = {}
            for key, item in value.items():
                escaped = _escape_key(str(key))
                next_prefix = f"{prefix}.{escaped}" if prefix else escaped
                walk(item, next_prefix)
        elif isinstance(value, list):
            if not value and keep_empty and prefix:
                flat[prefix] = []
            for index, item in enumerate(value):
                next_prefix = f"{prefix}[{index}]" if prefix else f"[{index}]"
                walk(item, next_prefix)
        else:
            flat[prefix] = value

    walk(data)
    return flat


def unflatten(flat: dict[str, Any]) -> Any:
    root: Any = {}
    first = True
    for path, value in flat.items():
        tokens = parse_path(path)
        if not tokens:
            return value
        if first and isinstance(tokens[0], int):
            root = []
        first = False
        set_(root, path, value)
    return root


def _escape_key(key: str) -> str:
    return key.replace("\\", "\\\\").replace(".", "\\.").replace("[", "\\[").replace("]", "\\]")
