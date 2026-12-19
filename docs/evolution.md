# How songs evolve

This project takes the descriptions of songs you rated, combines their musical characteristics over several generations, and returns one new descriptor. The result is a composition brief that reflects the search through your musical preferences.

## Process at a glance

```mermaid
flowchart TD
    A["Rated playlist"] --> B["Prepared and validated JSON"]
    B --> C["Generation 0: 74 seeds"]
    C --> D["Prepare preference estimator and favorites"]
    D --> E["Score initial population"]
    E --> F["Preserve elites and select parents"]
    F --> G["Clone, cross and mutate descriptors"]
    G --> H["Repair and validate"]
    H --> I["Score children and build next population"]
    I --> J{"Generation 10 reached?"}
    J -->|No| F
    J -->|Yes| K["Weighted draw among generation 10 children"]
    K --> L["One selected descriptor in JSON"]
    L -.-> M["Future composition with AI"]
```

**Reading the examples:** the real dataset contains 74 seeds. To make every step easy to follow, the examples below use a four-seed population with invented characteristics, distances and scores. They illustrate the behavior of the algorithm, not an actual run or the exact values of every schema field.

## 1. Prepare the initial population

Before evolution starts, the musical characteristics of the rated songs are prepared in [`data/songs_genotypes.json`](../data/songs_genotypes.json). The program reads this dataset, validates the records and uses all of them as generation zero.

Imagine our playlist contains these four seeds:

| Descriptor       | Seed A               | Seed B               | Seed C       | Seed D       |
| ---------------- | -------------------- | -------------------- | ------------ | ------------ |
| User rating      | **9/10**             | **8/10**             | **6/10**     | **4/10**     |
| `macro`          | 100 BPM, 3/4, AABA   | 124 BPM, 4/4, ABAB   | 110 BPM, 4/4 | 145 BPM, 4/4 |
| `harmony`        | Simple               | Complex              | Moderate     | Simple       |
| `rhythm`         | 3 attacks / 12 slots | 4 attacks / 16 slots | Regular      | Syncopated   |
| `contour_timbre` | Soft                 | Bright               | Warm         | Rough        |

Each seed has its own ID, `generation: 0`, an empty `parent_ids` list, a real `user_rating` and the four-block `genotype`. The record also includes source information, a 12-value summary derived from the genotype and normalized loudness measurements.

The loader rejects invalid or inconsistent records, including stale feature vectors. The GA starts from the prepared JSON; extracting and preparing the song descriptors happens before this run.

## 2. Prepare the evaluator and score generation zero

The program sets up two sources of information that remain fixed throughout the run:

- **All rated seeds:** the preference estimator compares candidates with these songs and predicts a rating from their nearest musical neighbors. It selects the number of neighbors using exploratory leave-one-out validation.
- **Favorite seeds:** the imitation component compares candidates with songs rated at least 7/10 or in the top quarter of ratings, including ties. In our example, these are A and B.

The program then calculates the hybrid fitness of every seed. The rating we provided is not itself the fitness.

| Seed | Real user rating | Example fitness |
| ---- | ---------------: | --------------: |
| A    |                9 |            0.90 |
| B    |                8 |            0.80 |
| C    |                6 |            0.60 |
| D    |                4 |            0.40 |

These fitness values are illustrative. In the actual run, the same evaluator scores the initial seeds and newly created children.

## 3. Select parents and protect the best candidates

To create generation 1, we first rank the eligible individuals by fitness. The algorithm protects up to two of them as **elites**.

In this example, A and B are protected. They carry over with the same IDs, genotypes and cached fitness scores. The other two population slots must be filled with new children.

For each of the two slots, the program draws a parent from the current population using fitness-weighted selection (roulette).

```text
Selection probability = individual fitness / sum of all fitness values
```

| Candidate | Fitness | Chance per draw |
| --------- | ------: | --------------: |
| A         |    0.90 |          33.33% |
| B         |    0.80 |          29.63% |
| C         |    0.60 |          22.22% |
| D         |    0.40 |          14.81% |

```mermaid
pie showData
    title Example parent-selection probabilities (%)
    "A" : 33.33
    "B" : 29.63
    "C" : 22.22
    "D" : 14.81
```

Suppose the two draws select A and B. This is just one possible outcome; C or D could have been selected, and the same parent can be drawn more than once. Even protected elites can participate as parents. If all weights are zero, selection is uniform.

## 4. Create new children

The algorithm clones the selected parents to create new records. These children receive new IDs, their birth generation (1), and initially the ID of the parent they were copied from. Their inherited ratings and fitness scores are cleared.

### 4.1. Crossover

The default probability of crossover is **80% per pair**. When it happens, one to three complete blocks are exchanged between the two copies.

Suppose we exchange `rhythm` and `contour_timbre` between our two children. Each child now receives characteristics from both A and B, and both parent IDs are recorded.

```mermaid
flowchart TB
    subgraph Parents["Selected parents"]
        direction LR
        A["A · 100 BPM, 3/4<br/>Simple harmony<br/>12-slot rhythm · Soft"]
        B["B · 124 BPM, 4/4<br/>Complex harmony<br/>16-slot rhythm · Bright"]
    end
    A --> X["Exchange rhythm and contour/timbre"]
    B --> X
    X --> C1["G1-X<br/>100 BPM, 3/4 · Simple<br/>16-slot rhythm · Bright"]
    X --> C2["G1-Y<br/>124 BPM, 4/4 · Complex<br/>12-slot rhythm · Soft"]
```

| Block            | G1-X inherits from | G1-Y inherits from |
| ---------------- | ------------------ | ------------------ |
| `macro`          | A                  | B                  |
| `harmony`        | A                  | B                  |
| `rhythm`         | B                  | A                  |
| `contour_timbre` | B                  | A                  |

G1-X has the slower tempo and meter of A, combined with B's rhythm and brighter sound. G1-Y has the complementary combination. The parents themselves are unchanged.

### 4.2. Repair incompatible characteristics

There is a problem with G1-X: it inherited a 3/4 meter but a 16-slot rhythm from B. For the binary subdivision in this example, 3/4 requires 12 slots.

The repair operation reconciles meter and subdivision, rescales the rhythm and bounds its parameters. G1-Y is similarly adjusted from a 12-slot grid to a 16-slot grid for 4/4.

```text
G1-X before repair:  3/4 meter + 16 slots
                     ●··· | ●··· | ●··· | ●···

G1-X after repair:   3/4 meter + 12 slots
                     ●··● | ··●· | ·●··
```

Each circle is an attack; each dot is an empty position. The second pattern is an illustrative 12-slot arrangement, not an exact trace of the repair function.

### 4.3. Mutation

Each child has a **5% chance** of mutation. Suppose mutation runs for G1-X and shifts its rhythm by one slot. G1-Y does not mutate in this example.

```text
G1-X before shift:    ●··● | ··●· | ·●··
G1-X after shift:     ·●·· | ●··● | ··●·
```

The mutation changes a characteristic without changing the child's two parent IDs or birth generation. The program repairs coupled values as needed, validates the descriptor and updates the derived 12-value summary after variation.

Neither crossover nor mutation is mandatory: a cloned child still receives its own ID and is evaluated even when its inherited characteristics remain unchanged.

## 5. Score the children

### What makes a candidate score well?

Let's calculate the fitness of G1-X. The algorithm uses the same three components that scored the seeds.

**Preference.** Compare G1-X with the original playlist. Suppose the estimator selects A, B and C as its nearest neighbors. The following weights are a didactic example of giving more influence to closer neighbors; they are not the exact weighting formula of the Python implementation.

| Neighbor | Example musical distance | Real rating | Example influence |
| -------- | -----------------------: | ----------: | ----------------: |
| A        |                     0.25 |           9 |               50% |
| B        |                     0.35 |           8 |               35% |
| C        |                     0.60 |           6 |               15% |

```text
Predicted rating = (9 × 0.50) + (8 × 0.35) + (6 × 0.15)
                 = 8.20 / 10

Preference       = (8.20 - 1) / 9
                 = 0.80
```

**Validity.** The repaired genotype passes validation, so its validity score is **1.00**.

**Imitation.** Compare G1-X against the favorite seeds A and B. A is the closest reference in the example, with a distance of 0.25. Imitation = 1 − 0.25 = **0.75**.

```mermaid
flowchart LR
    X["G1-X descriptor"] --> P["All rated seeds<br/>Preference 0.80"]
    X --> V["Validate descriptor<br/>Validity 1.00"]
    X --> I["Favorite seeds<br/>Imitation 0.75"]
    P --> F["Fitness 0.81"]
    V --> F
    I --> F
```

| Component   | Value | Weight | Contribution |
| ----------- | ----: | -----: | -----------: |
| Preference  |  0.80 |    70% |         0.56 |
| Validity    |  1.00 |    10% |         0.10 |
| Imitation   |  0.75 |    20% |         0.15 |
| **Fitness** |       |        |     **0.81** |

G1-X now has a fitness that the engine can use in the next weighted draw. Its predicted rating does **not** become a new real user rating.

The program evaluates G1-Y in the same way. Suppose its fitness is 0.72.

## 6. Build the next generation

The engine combines the two protected elites with the newly evaluated children. The population size remains the same.

```mermaid
flowchart LR
    subgraph G0["Generation 0"]
        A["A · 0.90"]
        B["B · 0.80"]
        C["C · 0.60"]
        D["D · 0.40"]
    end
    A --> E["A · 0.90<br/>Protected elite"]
    B --> F["B · 0.80<br/>Protected elite"]
    A --> G["G1-X · 0.81<br/>New child"]
    B --> G
    A --> H["G1-Y · 0.72<br/>New child"]
    B --> H
    C -. "Not selected" .-> R["Leave evolving population"]
    D -. "Not selected" .-> R
    subgraph G1["Generation 1"]
        E
        F
        G
        H
    end
```

Notice that G1-X has a higher fitness than B, while A still has the highest fitness. G1-X can now be selected as a parent and may pass its combined characteristics to new descendants.

C and D are no longer members of the evolving population in this example. Their original ratings and descriptors remain available to the preference estimator, which always uses the initial seeds.

With the real dataset, there are 74 individuals in each population. When two elites are protected, the engine fills the remaining 72 slots with children.

## 7. Repeat for ten generations

Generation 1 becomes the population from which we select parents for generation 2. The same cycle continues until generation 10.

```mermaid
flowchart LR
    S["G0<br/>74 seeds"] --> G1["G1<br/>74 individuals"]
    G1 --> G2["G2<br/>74 individuals"]
    G2 --> M["..."]
    M --> G9["G9<br/>74 individuals"]
    G9 --> G10["G10<br/>74 individuals"]
```

Each generation may change which characteristics are common in the population. In our simplified example, descendants of G1-X could retain parts of A's macro block and B's brighter timbre and later inherit additional blocks from other parents.

An individual can be protected as an elite for at most three consecutive generations. It can still be selected as a parent after reaching that limit. This allows new descendants to enter the population without permanently protecting the same individuals.

**One documented run** produced the following evaluation counts:

| Generation | New fitness evaluations | Population size |
| ---------- | ----------------------: | --------------: |
| 0          |                      74 |              74 |
| 1–10       |       72 per generation |              74 |
| Total      |                 **794** |               — |

These counts describe a run in which two eligible elites retained cached scores in every later generation. Counts can differ if fewer elites are preserved; the number of population slots remains fixed.

The estimator and the favorite reference set are not updated with the children's predicted ratings. All descendants continue to be compared to the original rated songs.

## 8. Select one descendant from generation 10

The engine finishes with a population of 74 individuals. It does not automatically return the one with the highest fitness.

Instead, it filters the final population to include **only children born in generation 10**, then performs one last weighted draw.

To illustrate, suppose the four-individual example ends with the following population:

| Individual | Birth generation | Fitness | Eligible for final draw? |
| ---------- | ---------------: | ------: | ------------------------ |
| G8-P       |                8 |    0.92 | No — protected elite     |
| G9-Q       |                9 |    0.86 | No — protected elite     |
| G10-X      |               10 |    0.81 | Yes                      |
| G10-Y      |               10 |    0.78 | Yes                      |

```mermaid
flowchart TD
    F["Final population"] --> E["Earlier elites<br/>G8-P · G9-Q"]
    F --> C["New children<br/>G10-X · G10-Y"]
    E --> N["Excluded from final draw"]
    C --> R["Fitness-weighted draw"]
    R --> X["G10-X · 50.94%"]
    R --> Y["G10-Y · 49.06%"]
```

The two eligible scores add up to 1.59. G10-X is slightly more likely to win, but G10-Y could be the selected child. Suppose the draw returns G10-Y.

## 9. Return the descriptor

The CLI prints the selected record as JSON. Here is an illustrative excerpt of G10-Y's metadata, not a complete runnable record:

```json
{
  "individual_id": "G10-Y",
  "generation": 10,
  "parent_ids": ["G9-Q", "G9-R"],
  "user_rating": null,
  "predicted_rating": 7.3
}
```

The full record also includes the four-block genotype, the derived characteristics, and the fitness component breakdown. For example, the final descriptor could describe the following combination (illustrative values):

| Block          | Selected idea                  |
| -------------- | ------------------------------ |
| Macro          | 100 BPM, 3/4, AABA             |
| Harmony        | Moderate complexity            |
| Rhythm         | Four attacks on a 12-slot grid |
| Contour/timbre | Bright sound, moderate density |

The example's predicted rating of 7.3 gives a normalized preference of 0.70. With validity of 1.00 and imitation of 0.95, its fitness is 0.49 + 0.10 + 0.19 = **0.78**, matching the final-draw table. Its measured loudness and real user rating are unavailable, because it is a new song idea rather than an evaluated recording.

The adapter returns additional run information internally: generation history, lineage, preference-validation diagnostics, the final population and its highest-scoring individual. The CLI prints only the selected descriptor.

The next step in the project is to use this descriptor as a brief for composition with AI and obtain real feedback on the resulting song. That is separate from the current evolution process.

## Further reading and visual experiments

- [Algoritmos Genéticos y Cromosomas Musicales](Algoritmos%20Gen%C3%A9ticos%20y%20Cromosomas%20Musicales%283%29.md) — the genetic operators and the four descriptor blocks.
- [Composición Musical Evolutiva Híbrida](Composici%C3%B3n%20Musical%20Evolutiva%20H%C3%ADbrida%283%29.md) — musical distance, preference estimation and hybrid fitness.
- [Genetic operators simulator](simulador-musical.html) — try roulette selection, block crossover and fitness calculation.
- [Hybrid fitness simulator](simulador-fitness-hibrido.html) — explore distances, neighbors and favorite references.
