# Walkthrough: from a rated dataset to a selected child

Run this from the repository root after [setting up the environment](../README.md#quickstart):


```mermaid
flowchart LR
    main["main"] --> load["load_songs_genotypes"] --> evolve_music["evolve_music"] --> evolve["evolve"]

    subgraph loop["evolve loop"]
        direction TB
        gen0["evaluate generation 0"] --> select["select"]
        select --> clone["clone"]
        clone --> vary["vary"]
        vary --> evaluate["evaluate"]
        evaluate --> replace["replace"]
        replace -. "next generation" .-> select
    end

    evolve -.-> loop
    evolve_music -- "final population + history" --> evolve
    main -- "selected descriptor" --> evolve_music
    main --> stdout["JSON on stdout"]
```

## 1. Load and validate the seed records

[`src/main.py`](../src/main.py) → `main` reads the dataset path and passes it to `load_songs_genotypes` in [`src/music/ingest.py`](../src/music/ingest.py). The loader decodes the file as JSON, requires an array of at least two records, and calls `validate_rated_song_records` in [`src/music/validators.py`](../src/music/validators.py). It returns the validated records as a list.

Each seed has a unique `individual_id`, `generation: 0`, and an empty `parent_ids` list. It also has a `user_rating` from 1 to 10, source metadata with title and artist, the four-block `genotype`, and `phenotype_metrics` with normalized loudness and the exact `feature_vector_12d`. `validate_record` checks that metadata, calls `validate_genotype` to check the chromosome, and compares the stored vector with `build_feature_vector_12d` from [`src/music/transform.py`](../src/music/transform.py).

[`data/example.json`](../data/example.json) shows the shape of a single record. Use [`data/songs_genotypes.json`](../data/songs_genotypes.json) for a runnable dataset: the single-record example is not an array and has a stale feature vector. `refresh_features` can recalculate a record's vector in memory; the loader rejects stale vectors rather than silently changing them.

## 2. Set up the music-specific inputs and callbacks

`main` passes the records to `evolve_music` in [`src/music/musicGA.py`](../src/music/musicGA.py). The adapter validates the records again so direct callers get the same checks, collects their IDs, and starts an empty lineage list. Then it sets up one run:

| Function or class                                                                             | What it prepares                                                                                                                                                                                                 |
| --------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `UserRatingConsolidator` in [`types.py`](../src/music/types.py)                               | Uses `build_distance_matrix` and `calculate_neighbor_validation_errors` in [`fitness/preference.py`](../src/music/fitness/preference.py) to pick a neighbor count. Stores the seeds and diagnostics for the run. |
| `select_reference_genotypes` in [`fitness/references.py`](../src/music/fitness/references.py) | Chooses the subset of highly rated seed genotypes used for imitation.                                                                                                                                            |
| `MusicIndividual` in [`types.py`](../src/music/types.py)                                      | Makes a copy of each seed record with a separate fitness attribute for the engine. All seeds enter the initial population.                                                                                       |
| `build_fitness_evaluator` in [`fitness/evaluation.py`](../src/music/fitness/evaluation.py)    | Creates the scoring callback with the rating consolidator and references.                                                                                                                                        |
| `build_offspring_preparer` in [`steps.py`](../src/music/steps.py)                             | Creates the child-preparation callback with the run's set of used IDs and its lineage list.                                                                                                                      |

The adapter passes the population, both callbacks, the music `apply_crossover` and `apply_mutation` functions, and `MUSIC_DEFAULT_CONFIG` from [`src/config/ga_config.py`](../src/config/ga_config.py) to `evolve` in [`src/GA/ga.py`](../src/GA/ga.py). This is where the generation loop runs.

## 3. Score generation zero

`evolve` copies the starting population and calls `evaluate_fitness` in [`src/GA/fitness.py`](../src/GA/fitness.py). That batch function calls the music evaluator for every individual without a valid cached score. The music evaluator calls `score_music_descriptor`, which:

1. Calls `UserRatingConsolidator.predict`. That method compares the genotype with the rated seeds using `musical_distance` in [`src/music/distance.py`](../src/music/distance.py), then calls `predict_from_neighbors` to estimate a rating. `normalize_rating` converts the result to a 0–1 preference score.
2. Calls `validate_genotype` and assigns the validity score of `1.0`.
3. Compares the genotype with the imitation references and computes `1 − nearest distance`. `hybrid_score` combines the three components.

The music evaluator stores `predicted_rating` and `fitness_components` in the record and returns a finite scalar. The generic batch evaluator stores the scalar in the individual's fitness attribute and validates that it is nonnegative and represents one maximizing objective. `evolve` records the initial evaluation count as `gen=0` in the history. See [Evolution](evolution.md#what-makes-a-candidate-score-well) for the scoring rationale and an example calculation.

## 4. Build and evaluate each new generation

`evolve` repeats these steps for generations 1 through 10 with the default music configuration:

| Step                     | What gets called and what happens                                                                                                                                                                                                                                                                                                               |
| ------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Preserve elites**      | `_select_and_copy_elites` in `GA/ga.py` ranks eligible candidates and calls `preserve_elites` in [`GA/steps.py`](../src/GA/steps.py) to copy up to two. The engine tracks how many consecutive times each elite has been protected.                                                                                                             |
| **Choose parents**       | `_select_parents` in `GA/ga.py` calls `roulette_wheel_selection` in [`GA/helpers.py`](../src/GA/helpers.py) once for each remaining population slot. Even a candidate that can no longer be carried over as an elite can still be drawn as a parent.                                                                                            |
| **Initialize children**  | `clone_parents` copies the selected parents. The music `prepare_offspring` callback gives each copy a unique ID, generation, and initial parent ID, clears inherited ratings and scores, refreshes and validates its record, and logs its lineage. The engine invalidates its cached fitness so even a child with unchanged genes is evaluated. |
| **Cross pairs**          | `GA/steps.py:apply_crossover` makes one probability check per consecutive pair. If it runs, `music/steps.py:apply_crossover` calls `crossover` to exchange whole blocks, repair and refresh both children, and update both lineage entries with the two parents' IDs, without duplicates.                                                       |
| **Mutate individuals**   | `GA/steps.py:apply_mutation` makes one probability check per child. `music/steps.py:apply_mutation` calls `mutate_genotype` on the selected child, repairs coupled rhythm values as needed, and refreshes the stored features.                                                                                                                  |
| **Evaluate and replace** | `GA/fitness.py:evaluate_fitness` scores children through the same music callback. `GA/steps.py:replace_population` joins eligible elite copies and evaluated children, keeping population size fixed. The engine logs the generation (`gen`) and the number of evaluations (`nevals`).                                                          |

Crossover or mutation can change which rhythm grid the genotype requires. Both paths use `repair_genotype` in `music/steps.py` to reconcile meter and subdivision, rescale and bound each pattern, and validate the updated genotype before `refresh_features` regenerates the summary.

## 5. Pick the result and print it

`evolve` returns the final population and history to `evolve_music`. The adapter's `_select_final_generation_child` filters the population by birth generation and runs a separate fitness-weighted draw. It gives equal chances if all eligible scores are zero and raises an error if no final-generation child exists. It then copies the selected child into a plain record and validates it.

`evolve_music` returns `(winner, history, details)`. The details contain `preference_validation`, `lineage`, `final_population`, and `best_overall` (the highest-scoring member of the **final population**, which can differ from the roulette winner). `main` takes element `[0]` and prints only the winner, including its genotype, `parent_ids`, `predicted_rating`, and component scores. Its `user_rating` is `null` because there is no listener rating for the child. Its measured loudness is also `null`; the `-14.0` LUFS target describes intended loudness for a future render.

In a sample run with the bundled dataset, the history recorded 74 evaluations at generation zero and 72 per later generation: two elites kept their cached fitness and 72 children were evaluated at each step. The final population still had 74 individuals, and the printed winner was born in generation 10. The selected ID, genes, and score breakdown can vary on another run.
