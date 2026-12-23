# 15 Smart Pointers and Linear Types

Recursive enums own their children directly without `Box<T>`.
`Shared<T>` uses atomic reference counting and is `linear`: consume it explicitly with `std.sync.Shared.release(move s)`.
