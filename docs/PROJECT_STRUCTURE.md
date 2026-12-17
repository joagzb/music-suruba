# Project structure and execution

Start with `src/main.py`, then read `src/music/musicGA.py`, `src/GA/ga.py` and `src/GA/steps.py`. The command evolves musical descriptors from a prepared dataset; it does not generate audio.


## How evolution works

1. `main.py` loads a JSON array of rated records and calls the music adapter. The adapter supplies the generic engine with music-specific individuals, fitness and variation functions.
2. `GA/ga.py` validates the parameters, copies the population and evaluates individuals without valid fitness.
3. For each generation, it copies eligible best individuals as elites and calls `roulette_wheel_selection` to select parents in proportion to fitness. An individual can be protected for at most `max_elite_generations` consecutive generations (default 3); an offspring starts a new protection history even when variation leaves it unchanged. If too few are eligible, offspring fill the remaining slots. Zero-total fitness uses equal chances; negative or nonfinite scores are rejected. Selection requires a single maximizing objective. Seed NumPy's global random state for reproducible selection.
4. It clones the parents, optionally prepares offspring metadata, applies crossover to pairs, then applies mutation independently. Changed individuals have their cached fitness invalidated.
5. It evaluates offspring, replaces the population with elites and offspring, and records generation and evaluation counts. The music adapter selects the best novel final child and the command prints it as JSON.

The generic engine takes the problem-specific functions directly instead of a configured toolbox. This keeps music rules out of `GA` while allowing different representations and operators.

## Fitness and input metadata

The default score combines predicted preference (70%), rule validity (10%) and similarity to highly rated reference genotypes (20%). The rule score is currently 1 for every valid genotype; it does not grade musical quality. The preference estimator is experimental and may perform worse than a constant-rating baseline.

The 12-dimensional feature vector summarizes genotype fields and is validated against them. Fitness compares the genotype directly; it does not separately weight that summary. Seed loudness is validated but is not a separate fitness component. A generated descriptor has a loudness target rather than a measured value because the application does not produce audio.

## Source files

| Path | Purpose |
| --- | --- |
| `src/main.py` | Command-line entry point for prepared rated-song datasets. |
| `src/DataContraints.py` | Shared numerical and categorical constraints. |
| `src/GA/ga.py` | Generic generation loop and parameter validation. |
| `src/GA/steps.py` | Copying, crossover, mutation and replacement. |
| `src/GA/helpers.py` | Roulette selection. |
| `src/GA/fitness.py` | Evaluates and validates fitness for the generic GA. |
| `src/config/ga_config.py` | Defines the GA configuration object, defaults and validation, including the elite protection limit. |
| `src/music/fitness/hybrid.py` | Normalizes ratings and combines preference, rules and imitation scores. |
| `src/music/fitness/references.py` | Chooses highly rated reference indices, including ties. |
| `src/music/fitness/distance.py` | Measures distances between musical descriptors. |
| `src/music/fitness/preference.py` | Predicts listener ratings with distance-weighted KNN and exploratory leave-one-out diagnostics. |
| `src/music/fitness/rules.py` | Validates a descriptor and returns a rule score of 1 for valid inputs. |
| `src/music/fitness/evaluation.py` | Calculates predicted preference, rule and reference-imitation components and combines them. |
| `src/music/arrangements.py` | Loads and validates an array of at least two rated generation-zero records. |
| `src/music/helper.py` | Validates descriptor genotypes and record metadata. |
| `src/music/ingest.py` | Reads prepared JSON from the root `data/` directory without imposing a song schema. |
| `src/music/steps.py` | Swaps whole descriptor blocks, mutates one gene family, repairs coupled rhythm values and refreshes features. |
| `src/music/features.py` | Recalculates the derived 12-dimensional feature vector. |
| `src/music/euclidean.py` | Generates Euclidean rhythms. |
| `src/music/musicGA.py` | Adapts descriptor records and their fitness to the generic engine and tracks child provenance. |
| `__init__.py` files | Mark the source directories as Python packages. |

`tests/` contains automated checks for the current descriptor pipeline and generic engine. `odd/tasks/evolutionary-music.md` records historical specifications and progress. The current descriptor implementation differs from the earlier `block_a`–`block_d` design; it does not generate notes or MIDI.

Place prepared files in `data/` and use `read_music_json("song.json")` from `music.ingest`. It returns the parsed JSON without interpreting its musical properties; paths outside `data/` are rejected.

Pass a `GAConfig` object to `evolve_music` or the generic `evolve` to configure the run. `evolve_music` defaults to `MUSIC_DEFAULT_CONFIG`. Elite histories are tracked within each `evolve` call; starting another call starts new histories.
