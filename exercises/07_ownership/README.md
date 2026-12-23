# 07 Ownership

Blood checks ownership at compile time with **no lifetime parameters**:
- Bare parameters borrow read-only.
- `mut` parameters borrow exclusively; repeat `mut` at the call site.
- `move` parameters take ownership; repeat `move` at the call site.
- Use `.clone()` when you need an owned copy after a move.

See `blood guide ownership`.
