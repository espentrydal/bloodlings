# 08 Options

`Option<T>` uses dot-shorthand variants `.Some(v)` and `.None` (never bare `Some`/`None`).
Use `??` for defaults and `let .Some(v) = opt else { return ... }` for early returns.
