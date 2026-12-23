# 09 Errors

Error clauses go after the return type: `fn f(x: T) -> U fails { E }`.
Use `fail E {}` to raise, `?` to propagate, `??` for a default, and `try { ... } catch { E { .. } => v }` to handle.
See `blood guide effects`.
