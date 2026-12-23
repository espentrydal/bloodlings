# 01 Variables

In Blood:
- `let` bindings are **mutable by default** (there is no `let mut`).
- Integer literals need a type annotation or suffix (`let x: u64 = 5` or `5u64`).
- Stateful loops use `loop (i: u64 = 0, acc: u64 = 0) { ... continue(i + 1, acc + i) }`.

See `blood guide language` for details.
