# Bloodlings

Small, progressive exercises to learn [Blood](https://github.com/anomalyco/blood) (`0.0.19`) — adapted primarily from **Rustlings**, plus **Ziglings**-style `defer`/`errdefer` exercises and **Blood-specific** effect/concurrency exercises.

## Requirements

- Blood installed (`~/.blood/bin/blood` or on `PATH`)
- Python 3 (stdlib only, no extra packages)

## Usage

```sh
./bloodlings                  # verify exercises in order (stops at first failure)
./bloodlings watch            # re-run verify whenever you edit an exercise
./bloodlings run <name>       # check a single exercise
./bloodlings hint [name]      # show hint for an exercise (or first failing)
./bloodlings list             # list all 45 exercises with Done/Pending status
./bloodlings solution <name>  # print the reference solution
```

## Maintainer checks

```sh
./bloodlings check-solutions  # verify every solution passes `blood test`
./bloodlings check-exercises  # verify only intro1 passes initially
```

## Curriculum (45 exercises)

- **From Rustlings:** `00_intro`, `01_variables`, `02_functions`, `03_if`, `04_primitive_types`, `04_structs_enums`, `05_collections`, `06_ownership`, `07_options`, `08_errors`, `09_strings`, `10_modules`, `10_generics_traits`, `11_concurrency`, `12_smart_pointers`, `13_traits`, `14_iterators`, `15_conversions`, `quizzes`
- **From Ziglings:** `16_defer` (`defer` LIFO ordering and `errdefer` failure-only cleanup)
- **Blood-specific:** `09_effects` (`needs`/`provide`, `Clock.Fixed`, `MemFs`), `quiz2`, `12_smart_pointers/smart_pointers2` (linear `Shared<T>` release), `11_concurrency/tasks1` (deterministic `race`)

### Rustlings topics intentionally skipped
- `16_lifetimes`: Blood has no lifetime parameters; view origins are inferred automatically.
- `21_macros`: Blood has no `macro_rules!`; compile-time code generation uses `@derive(...)`.
- `22_clippy`: Replaced by `blood lint` in Blood.
