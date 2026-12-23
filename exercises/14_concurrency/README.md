# 14 Concurrency

Structured concurrency runs inside `provide { std.tasks.Tasks.Deterministic }` (in tests) or `PoolTasks` (threads).
`race { ... }` picks the first finishing branch and cancels/joins the rest.
See `blood guide concurrency`.
