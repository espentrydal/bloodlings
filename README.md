# Bloodlings

Interactive, progressive exercises to learn [Blood](https://github.com/anomalyco/blood) (`0.0.19`) — adapted primarily from **Rustlings v6**, plus **Ziglings**-style `defer`/`errdefer` exercises and **Blood-specific** effect/concurrency exercises.

## Requirements

- Blood installed (`~/.blood/bin/blood` or on `PATH`)
- Python 3 (stdlib only, no extra packages)

## Usage

```sh
./bloodlings                    # interactive watch mode on a TTY (verify when piped)
./bloodlings watch --manual-run # disable auto-rerun; press `r` to rerun
./bloodlings verify [--all]     # check exercises in order (caches progress)
./bloodlings run <name>         # check a single exercise
./bloodlings hint [name]        # show hint for current (or named) exercise
./bloodlings list [--refresh]   # list all exercises with progress bar
./bloodlings jump <name>        # set the current exercise
./bloodlings reset <name>       # revert an exercise via git checkout
./bloodlings solution <name>    # print the reference solution
```

### Interactive watch keys

| Key | Action |
|---|---|
| `h` | Show hint for the current exercise |
| `d` | Show topic docs (`README.md`) and `blood guide` reference |
| `n` | Advance to the next pending exercise |
| `r` | Rerun the current exercise |
| `l` | Show exercise list (and optionally jump) |
| `c` | Jump to an exercise by name |
| `s` | Show the reference solution |
| `x` | Reset the current exercise via `git checkout` |
| `q` | Quit (progress saved in `.bloodlings-state.txt`) |

## Maintainer checks

```sh
python3 -m unittest discover -s tests -v  # run runner unit and repo integrity tests
./bloodlings check-solutions              # verify every solution passes `blood test`
./bloodlings check-exercises              # verify only intro1 passes initially
```

## Notes on Blood LSP / editor support

Bloodlings checks each exercise in an isolated `.bloodlings-run/` project so broken exercises never block each other. Output paths are rewritten back to `exercises/...` for easy jumping. Because standalone exercise files sit outside a single `package.blood` workspace, `blood lsp` does not automatically index `exercises/` together — use `bloodlings watch` for live diagnostics as you edit.

## Curriculum (45 exercises)

- **From Rustlings:** `00_intro`, `01_variables`, `02_functions`, `03_if`, `04_primitive_types`, `05_structs_enums`, `06_collections`, `07_ownership`, `08_options`, `09_errors`, `10_strings`, `12_modules`, `13_generics_closures`, `14_concurrency`, `15_smart_pointers`, `16_traits`, `17_iterators`, `18_conversions`, `quizzes`
- **From Ziglings:** `19_defer` (`defer` LIFO ordering and `errdefer` failure-only cleanup)
- **Blood-specific:** `11_effects` (`needs`/`provide`, `Clock.Fixed`, `MemFs`), `quiz2`, `15_smart_pointers/smart_pointers2` (linear `Shared<T>` release), `14_concurrency/tasks1` (deterministic `race`)

### Rustlings topics intentionally skipped
- `16_lifetimes`: Blood has no lifetime parameters; view origins are inferred automatically.
- `21_macros`: Blood has no `macro_rules!`; compile-time code generation uses `@derive(...)`.
- `22_clippy`: Replaced by `blood lint` in Blood.

