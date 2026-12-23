# 19 Defer and Errdefer

Borrowed in spirit from Zig / Ziglings:
- `defer` runs in reverse (LIFO) order on normal exit, `return`, `?`, `fail`, `break`, or `continue`.
- `errdefer` runs **only** when the function exits with a failure.
