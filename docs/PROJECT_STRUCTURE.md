# Project structure

Music Suruba evolves high-level musical descriptors from a prepared JSON dataset of rated songs. The code has two layers: `src/GA/` runs a generic genetic algorithm, and `src/music/` defines what a candidate looks like, how it changes, how it is scored, and which result is returned.

Read [Evolution](evolution.md) for the concepts and design decisions, or follow the [Walkthrough](walkthrough.md) to trace a run from the dataset to the printed JSON.

## Entry point and configuration

| Path | Responsibility |
| --- | --- |
| [`src/main.py`](../src/main.py) | Reads the positional dataset path, loads the seeds, and prints the selected descriptor as JSON. |
| [`src/DataContraints.py`](../src/DataContraints.py) | Defines the schema fields, enums, value ranges, mutation steps, fitness weights, and GA defaults. |
| [`src/config/`](../src/config/) | Run configuration. [`ga_config.py`](../src/config/ga_config.py) validates `GAConfig` and defines the generic and music defaults. |

## Generic evolution engine

[`src/GA/`](../src/GA/) owns the generation loop. It receives problem-specific functions from the caller and works with fitness values without inspecting the music genotype.

| File | Responsibility |
| --- | --- |
| [`ga.py`](../src/GA/ga.py) | Runs evolution, selects parents and eligible elites, and returns the final population with a log of evaluation counts. |
| [`fitness.py`](../src/GA/fitness.py) | Evaluates candidates whose fitness is missing or invalidated. Checks that each has one finite, nonnegative maximizing score. |
| [`steps.py`](../src/GA/steps.py) | Copies parents and elites, applies crossover and mutation across a batch, invalidates cached scores when variation runs, and combines elites and children. |
| [`helpers.py`](../src/GA/helpers.py) | Converts roulette weights to probabilities and samples an index. |

## Music adapter

[`src/music/`](../src/music/) owns the descriptor format, music-specific operators, and evaluation.

| File | Responsibility |
| --- | --- |
| [`ingest.py`](../src/music/ingest.py) | Loads a JSON array of rated generation-zero descriptors and validates it before returning the records. |
| [`musicGA.py`](../src/music/musicGA.py) | Sets up the music callbacks, runs `GA.ga.evolve` with `MUSIC_DEFAULT_CONFIG`, and selects a final-generation child. Returns the winner, history, and run details. |
| [`types.py`](../src/music/types.py) | Defines `MusicData`, `MusicIndividual`, and `RandomSource`. `UserRatingConsolidator` estimates ratings from nearby seeds and reports exploratory validation errors. |
| [`validators.py`](../src/music/validators.py) | Checks genotype fields and value ranges, meter and rhythm compatibility, record metadata, exact feature-vector consistency, and unique seed IDs. |
| [`transform.py`](../src/music/transform.py) | Calculates the 12-value summary from a genotype and refreshes the stored vector after variation. |
| [`steps.py`](../src/music/steps.py) | Prepares each cloned child and records its lineage. Defines what crossover does to one pair, what mutation does to one child, and how to repair coupled rhythm fields. |
| [`distance.py`](../src/music/distance.py) | Compares two genotypes using their four descriptor blocks. Builds Euclidean onset patterns for the rhythm comparison. |
| [`fitness/`](../src/music/fitness/) | Contains the scoring and rating-estimation logic listed below. |
| [`fitness/evaluation.py`](../src/music/fitness/evaluation.py) | Builds the fitness callback, normalizes predicted ratings, and combines preference, validity, and imitation into one score. |
| [`fitness/preference.py`](../src/music/fitness/preference.py) | Builds the seed distance matrix, predicts ratings from nearest neighbors, and calculates leave-one-out errors for candidate neighbor counts. |
| [`fitness/references.py`](../src/music/fitness/references.py) | Chooses highly rated seed genotypes as imitation references. |

The `__init__.py` files mark Python packages. The two `steps.py` files work together: the generic one decides **when and to whom** to apply an operator; the music one defines **how** that operator changes a descriptor.

## Data, checks, and project history

| Path | Responsibility |
| --- | --- |
| [`data/`](../data/) | Prepared input and a schema example. [`songs_genotypes.json`](../data/songs_genotypes.json) is runnable; [`example.json`](../data/example.json) illustrates a single record and has a stale feature vector. |
| [`tests/`](../tests/) | Automated checks for the engine, descriptor validation and operators, fitness, and CLI behavior. |
| [`docs/`](./) | The project map, evolution overview, and execution walkthrough. |
| [`odd/tasks/evolutionary-music.md`](../odd/tasks/evolutionary-music.md) | Historical specification and progress notes. The earlier `block_a`–`block_d` design differs from the current schema. |
| [`README.md`](../README.md) | Project entry page, setup instructions, and links to the guides. |
| [`requirements.txt`](../requirements.txt) | Project dependency list. |
| [`pyproject.toml`](../pyproject.toml) | Lint and format configuration. |
| [`LICENSE`](../LICENSE) | Project license. |

From the repository root with the virtual environment active:

```bash
PYTHONPATH=src python -m unittest discover -s tests
ruff check src
MYPYPATH=src mypy --explicit-package-bases --ignore-missing-imports src
```

In PowerShell, set `$env:PYTHONPATH = 'src'` and `$env:MYPYPATH = 'src'` before running the respective commands without the inline assignments. The mypy command checks the project source; `--ignore-missing-imports` allows it to run with untyped dependencies.
