# dotroute design notes

## 1) Chosen stack and package idea

- **Stack:** Python
- **Package:** `dotroute`
- **Problem:** small projects often need lightweight nested path access for JSON-like payloads without pulling in a larger query language.

## 2) PM stage

### MVP
A tiny, dependency-free package for `dict` / `list` traversal using dot-and-bracket paths.

### Success criteria
- Easy read API
- In-place write API that creates missing containers
- Delete helper
- Flatten / unflatten helpers
- Tests and README
- Ready for a public GitHub repo

### Release checklist
- [x] package skeleton
- [x] implementation
- [x] tests
- [x] README in English
- [x] MIT license
- [x] GitHub Actions CI file
- [x] initial public repository push

## 3) Spec / DX

### DX goals
- obvious path syntax: `users[0].name`
- zero runtime dependencies
- small function-based API instead of classes
- safe defaults with explicit `KeyError` on missing paths unless `default` is provided

### API shape
- `parse_path(path)`
- `get(data, path, default=MISSING)`
- `exists(data, path)`
- `set_(data, path, value)`
- `delete(data, path)`
- `flatten(data, keep_empty=False)`
- `unflatten(flat)`

### README structure
1. value proposition
2. install
3. quick start
4. path syntax
5. API reference
6. MVP scope / limitations
7. development
8. license

### Architecture
- `src/dotroute/core.py` — parser + operations
- `src/dotroute/__init__.py` — public exports
- `tests/test_core.py` — pytest coverage of primary flows
- `.github/workflows/ci.yml` — matrix test workflow
