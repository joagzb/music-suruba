# Project structure and execution

Start with `src/main.py`, then read `src/music/musicGA.py`, `src/GA/ga.py` and `src/GA/steps.py`. The command evolves musical descriptors from a prepared dataset; it does not generate audio.


## How evolution works

1. `main.py` loads a JSON array of rated records and calls the music adapter. The adapter supplies the generic engine with music-specific individuals, fitness and variation functions.
2. `GA/ga.py` validates the parameters, copies the population and evaluates individuals without valid fitness.
3. For each generation, it copies eligible best individuals as elites and calls `roulette_wheel_selection` to select parents in proportion to fitness. An individual can be protected for at most `max_elite_generations` consecutive generations (default 3); an offspring starts a new protection history even when variation leaves it unchanged. If too few are eligible, offspring fill the remaining slots. Zero-total fitness uses equal chances; negative or nonfinite scores are rejected. Selection requires a single maximizing objective. Seed NumPy's global random state for reproducible selection.
4. It clones the parents, optionally prepares offspring metadata, applies crossover to pairs, then applies mutation independently. Changed individuals have their cached fitness invalidated.
5. It evaluates offspring, replaces the population with elites and offspring, and records generation and evaluation counts. The music adapter uses roulette-wheel selection to choose from children born in the last generation, weighted by fitness. If all eligible scores are zero, each child has an equal chance. The command prints the selected child as JSON.

The generic engine takes the problem-specific functions directly instead of a configured toolbox. This keeps music rules out of `GA` while allowing different representations and operators.

## Fitness and input metadata

The default score combines predicted preference (70%), rule validity (10%) and similarity to highly rated reference genotypes (20%). The rule score is currently 1 for every valid genotype; it does not grade musical quality. The preference estimator is experimental and may perform worse than a constant-rating baseline.

The 12-dimensional feature vector summarizes genotype fields and is validated against them. Fitness compares the genotype directly; it does not separately weight that summary. Seed loudness is validated but is not a separate fitness component. A generated descriptor has a loudness target rather than a measured value because the application does not produce audio.

## Source files

| Path | Purpose |
| --- | --- |
| `src/main.py` | Command-line entry point for prepared rated-song datasets. |
| `src/DataContraints.py` | Shared constants and enums for descriptors, datasets, fitness, and GA defaults. |
| `src/GA/ga.py` | Generic generation loop and parameter validation. |
| `src/GA/steps.py` | Copying, crossover, mutation and replacement. |
| `src/GA/helpers.py` | Roulette selection. |
| `src/GA/fitness.py` | Evaluates and validates scalar or tuple fitness for the generic GA. |
| `src/config/ga_config.py` | Builds and validates GA configurations, including the elite protection limit. |
| `src/music/fitness/references.py` | Chooses highly rated reference indices, including ties. |
| `src/music/distance.py` | Generates Euclidean rhythms and measures distances between musical descriptors. |
| `src/music/fitness/preference.py` | Computes KNN distances and exploratory leave-one-out errors. |
| `src/music/types.py` | Defines music data types and the listener-rating predictor. |
| `src/music/fitness/evaluation.py` | Normalizes ratings, validates descriptors, and combines preference, rule, and imitation scores. |
| `src/music/ingest.py` | Loads and validates an array of at least two rated generation-zero records. |
| `src/music/validators.py` | Validates descriptor genotypes and record metadata. |
| `src/music/steps.py` | Creates children, tracks crossover lineage, swaps blocks, mutates genes and repairs rhythm values. |
| `src/music/types.py` | Defines music data, individual and random-source types. |
| `src/music/transform.py` | Recalculates the derived 12-dimensional feature vector. |
| `src/music/musicGA.py` | Adapts descriptor records and their fitness to the generic engine and tracks child provenance. |
| `__init__.py` files | Mark the source directories as Python packages. |

`tests/` contains automated checks for the current descriptor pipeline and generic engine. `odd/tasks/evolutionary-music.md` records historical specifications and progress. The current descriptor implementation differs from the earlier `block_a`–`block_d` design; it does not generate notes or MIDI.

Pass a prepared dataset path to `load_songs_genotypes` from `music.ingest` to load and validate its rated records.

`evolve_music` uses `MUSIC_DEFAULT_CONFIG` and always returns the selected descriptor, history, and run details. The generic `evolve` still accepts a `GAConfig`. Elite histories are tracked within each `evolve` call.
