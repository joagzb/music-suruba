# Project structure and execution

Start with `src/main.py`, then read `src/GA/ga.py` and `src/GA/steps.py` in that order. The runnable program is a **binary genetic-algorithm demonstration**, not yet a complete music generator.


## How evolution works

1. `main.py` creates binary individuals and supplies their fitness, crossover and mutation functions to `evolve`. A music application supplies its own functions instead.
2. `GA/ga.py` validates the parameters, copies the population and evaluates individuals without valid fitness.
3. For each generation, it copies eligible best individuals as elites and calls `roulette_wheel_selection` to select parents in proportion to fitness. An individual can be protected for at most `max_elite_generations` consecutive generations (default 3); an offspring starts a new protection history even when variation leaves it unchanged. If too few are eligible, offspring fill the remaining slots. Zero-total fitness uses equal chances; negative or nonfinite scores are rejected. Selection requires a single maximizing objective. Seed NumPy's global random state for reproducible selection.
4. It clones the parents, applies crossover to pairs, then applies mutation independently. Changed individuals have their cached fitness invalidated.
5. It evaluates changed offspring, replaces the population with elites and offspring, and records the generation and evaluation count. It returns the population and logbook; the demo selects and prints the best individual.

The generic engine takes the problem-specific functions directly instead of a configured toolbox. This keeps music rules out of `GA` while allowing different representations and operators.

## Source files

| Path | Purpose |
| --- | --- |
| `src/main.py` | Runnable binary example and command-line entry point. |
| `src/DataContraints.py` | Shared numerical and categorical constraints. |
| `src/GA/ga.py` | Generic generation loop and parameter validation. |
| `src/GA/steps.py` | Roulette selection, copying, crossover, mutation and replacement. |
| `src/GA/fitness.py` | Evaluates and validates fitness for the generic GA. |
| `src/config/ga_config.py` | Defines the GA configuration object, defaults and validation, including the elite protection limit. |
| `src/music/fitness/hybrid.py` | Normalizes ratings and combines three already-computed fitness scores; it does not calculate the musical scores. |
| `src/music/fitness/references.py` | Chooses reference indices from ratings; it does not analyze songs. |
| `src/music/arrangements.py` | Loads and validates legacy note-level seeds and four-block genotypes, and assembles legacy sections. These representations are distinct. |
| `src/music/helper.py` | Validates the four-block symbolic representation. |
| `src/music/ingest.py` | Reads prepared JSON from the root `data/` directory without imposing a song schema. |
| `src/music/steps.py` | Four-block harmony crossover at supplied section boundaries, plus legacy note-level crossover and pitch mutation. |
| `src/music/euclidean.py` | Generates Euclidean rhythms. |
| `src/music/repair.py` | Provides symbolic timing and pitch repair helpers. |
| `src/music/rhythm_metrics.py` | Calculates a rhythmic metric from symbolic events. |
| `src/music/evolution.py` | Connects note-level seeds and a supplied scorer to the generic GA; it is not the four-block pipeline. |
| `src/music/midi.py` | Exports a note-level seed section to MIDI. |
| `__init__.py` files | Mark the source directories as Python packages. |

`tests/` contains automated checks. `odd/tasks/evolutionary-music.md` records the specification and progress. Prepared song data is expected as JSON; the project does not download songs or analyze audio. Four-block expansion, complete fitness scoring, and their end-to-end music integration remain unfinished.

Place prepared files in `data/` and use `read_music_json("song.json")` from `music.ingest`. It returns the parsed JSON without interpreting its musical properties; paths outside `data/` are rejected.

Pass a `GAConfig` object to `evolve` or `evolve_section` to configure the run. Elite histories are tracked within each `evolve` call; starting another call starts new histories.

The legacy music adapter accepts finite signed scores and maps them to positive roulette weights: negative scores use `1 / (1 - score)` and nonnegative scores use `1 + score`. Selection probabilities change compared with raw scores, and rounding can make weights equal. Elitism and the final winner compare the original scores instead.
