# Genetic algorithms and musical chromosomes

## 1. What is a genetic algorithm?

A genetic algorithm (GA) is a search method inspired by biological evolution. Instead of building a single solution from scratch, it works with a population of possible solutions, selects some based on their estimated quality, combines their characteristics and makes small changes. The process is repeated over several generations.

Genetic algorithms transfer the principles of biological inheritance to evolutionary computing to solve optimization and search problems. While classical optimization methods usually advance from a single point using gradients or rigid deterministic rules, a GA simultaneously maintains a population of candidate solutions and subjects them to competition, recombination and random variation over successive generations.
The strength of this paradigm lies in the direct equivalence between biological concepts and computational data structures. Each potential solution is internally encoded as a genotype that can be manipulated by the algorithm, which must then be mapped to an observable phenotype to measure its actual performance against the problem.

In this application, the solutions are **song descriptors**, also known as musical chromosomes, which act as melodic, rhythmic and harmonic seeds that are combined, mutated and evaluated until a new song is assembled that preserves stylistic traits. We start with a repertoire rated by the user and look for new combinations of its musical characteristics, without mixing the audio files of the original songs.

For example, imagine two songs we like: one has a tempo of 100 BPM and the other has an interesting bass rhythm. A descendant could inherit the tempo of the first and the rhythm of the second.

### The complete process

```mermaid
flowchart TD
    A["Repertoire rated by the user"] --> B["Descriptor extraction and preparation"]
    B --> C["JSON · Generation 0"]
    C --> D["Calculate fitness"]
    D --> E["Select parents and elites"]
    E --> F["Cross over blocks and apply mutations"]
    F --> G["Repair, validate and evaluate offspring"]
    G --> H{"10 generations?"}
    H -->|No| E
    H -->|Yes| I["Weighted random selection of an offspring from the last generation"]
    I --> J["Final descriptor in JSON"]
    J -.-> K["Music composition with AI · later stage"]
```

**Reading the diagram:** we prepare the songs, evolve their descriptors and obtain a musical idea for a later composition stage. The current engine starts by reading the prepared JSON and ends by returning another JSON.

## 2. From biology to our project

The concepts of evolution can be translated into concrete data structures and operations.

| Concept | Meaning in a GA | In Music Suruba |
| --- | --- | --- |
| Population | Set of candidate solutions | Collection of descriptors that participate in a generation |
| Individual | A candidate solution | Record of a seed song or a descendant |
| Chromosome or genotype | Representation of a solution | The four blocks of musical characteristics |
| Gene | Characteristic of the chromosome | Tempo, time signature, onset density, sound brightness, etc. |
| Allele | Value of a gene | For example, 100 BPM or a 4/4 time signature |
| Phenotype | Observable expression of the genotype | The song that could be created from the descriptor, at a later stage |
| Fitness or aptitude | Score that guides the search | Estimation of preference, validity and similarity to favorites |
| Generation | One round of evolution | A new population of descriptors |

The difference between an individual and a chromosome is important: the individual also stores information about its origin, identifier and generation. The genotype contains the characteristics that we can inherit or modify.

## 3. How do we represent a song?

We do not need to represent every detail of a song to explore interesting combinations. The genotype works as a high-level description that can be compared, crossed over and modified.

The current schema organizes each chromosome into four blocks:

| Actual block | What does it represent? | Conceptual example of a gene |
| --- | --- | --- |
| `macro` | Tempo, tonal center, mode, time signature, register, form and intensity evolution | Tempo: 100 BPM; form: AABA |
| `harmony` | Level of harmonic simplicity or complexity | Relatively simple harmony |
| `rhythm` | Melody and bass onset patterns, subdivision and syncopation | 4 onsets in 16 positions |
| `contour_timbre` | Density, preference for chord tones and sound characteristics | Bright sound, moderate density |

```mermaid
flowchart TD
    G["Genotype · musical descriptor"]
    G --> A["macro<br/>Tempo · key · time signature · form"]
    G --> B["harmony<br/>Harmonic complexity"]
    G --> C["rhythm<br/>Onsets · subdivision · syncopation"]
    G --> D["contour_timbre<br/>Density · brightness · texture"]
    classDef macro fill:#dceafe,color:#173b70,stroke:#86a9d8
    classDef harmony fill:#fce7c7,color:#603800,stroke:#dcac63
    classDef rhythm fill:#d5efe4,color:#14513a,stroke:#75b49c
    classDef timbre fill:#eadff8,color:#4b307a,stroke:#ab91d1
    class A macro
    class B harmony
    class C rhythm
    class D timbre
```

Each block groups related characteristics. This way, for example, we can inherit the rhythmic section of a parent as a unit, instead of combining its values arbitrarily.

### Generation zero: the seed songs

In the current dataset, `data/songs_genotypes.json`, we have **74 records**. Each one includes:

- A unique identifier, generation 0 and an empty list of parents.
- Title, artist and actual user rating between 1 and 10.
- A `genotype` with the four musical blocks.
- A numerical summary of twelve values (`feature_vector_12d`) and normalized loudness data.

The twelve-value vector is calculated from the genotype: it is not an additional chromosome and does not replace the four blocks. It is updated after modifying the genotype. The loader checks that it is consistent and rejects invalid records.

**Conceptual example** (illustrative values, not a complete JSON record):

| Characteristic | Song A | Song B |
| --- | --- | --- |
| Actual rating | 9 | 8 |
| Tempo | 100 BPM | 124 BPM |
| Time signature | 4/4 | 4/4 |
| Form | AABA | ABAB |
| Harmony | Simple | Complex |
| Bass rhythm | Regular | Syncopated |
| Timbre | Soft | Bright |

## 4. How does a generation evolve?

### 4.1. Parent selection

First, we evaluate the individuals with a fitness function. The higher the fitness, the greater the chance that an individual will be selected as a parent.

We use **weighted roulette wheel selection**, where each candidate receives a probability proportional to its fitness:

```text
P(i) = fitness(i) / sum of fitness of the entire population
```

Simplified example with three candidates:

| Candidate | Fitness | Probability per draw |
| --- | ---: | ---: |
| A | 0.8 | 50% |
| B | 0.6 | 37.5% |
| C | 0.2 | 12.5% |

```mermaid
pie showData
    title Probability of selecting a parent (example)
    "A" : 50
    "B" : 37.5
    "C" : 12.5
```

Each draw is independent and allows candidates to be selected repeatedly. The best individual may not be selected, and the one with the lowest fitness still has a chance. If all fitness scores are zero, selection is uniform.

### 4.2. Elitism: preserving good solutions

Before creating offspring, the engine reserves up to two places for eligible individuals with the highest fitness. These pass to the next generation without changes and retain their evaluation.

In our project, each individual can be preserved as an elite for a maximum of three consecutive generations. After that, it can still be selected as a parent, but cannot remain protected as an elite indefinitely under that streak.

The goal is to balance two needs: making use of good solutions and preventing the entire population from turning into a few variants too quickly.

### 4.3. Crossing (crossover): inheriting characteristics

Copies of the selected parents are created, and between one and three complete blocks are exchanged per pair when the crossover operator is activated. The crossover probability is **80% per pair**.

In this example, we exchange the rhythm and contour/timbre blocks:

```mermaid
flowchart TB
    subgraph P["Parents"]
      direction LR
      PA["Parent A<br/>Macro A · Harmony A<br/>Rhythm A · Timbre A"]
      PB["Parent B<br/>Macro B · Harmony B<br/>Rhythm B · Timbre B"]
    end
    PA --> X["Exchange rhythm and contour/timbre"]
    PB --> X
    X --> C1["Offspring 1<br/>Macro A · Harmony A<br/>Rhythm B · Timbre B"]
    X --> C2["Offspring 2<br/>Macro B · Harmony B<br/>Rhythm A · Timbre A"]
```

### 4.4. Mutation

Mutation applies a controlled variation to a descendant. In our project, it is activated with a probability of **5% per offspring**, not per generation.

Mutation helps explore new values that would not result simply from exchanging blocks. An offspring can also be a copy without crossover or mutation; it still receives a new ID, generation and evaluation.

### 4.5. Repair: maintaining consistency between blocks

When combining two descriptors, incompatibilities can appear. Suppose the macro block provides a 3/4 time signature, but the inherited rhythmic block still uses a binary grid of 16 positions corresponding to 4/4.

| State | Time signature | Grid | Illustrative pattern |
| --- | --- | --- | --- |
| Before repair | 3/4 | 16 | ●··· ●··· ●··· ●··· |
| After repair | 3/4 | 12 | ●··● ··●· ·●·· |

Each dot represents a position without an onset and each circle a position with an onset. The second pattern is an illustration of how four onsets could be distributed on the new grid, not an exact trace of the operator.

Repair adjusts the parameters that depend on the time signature and subdivision, rescales and bounds the rhythmic patterns; it then validates the genotype and recalculates its derived characteristics.

### 4.6. Population replacement

The copies protected as elites and the evaluated offspring form the next generation.

```text
Previous population:                74 individuals
                          │
            ┌─────────────┴─────────────┐
            │                           │
       2 elites                    72 offspring
       unchanged                   selected and varied
            │                           │
            └─────────────┬─────────────┘
                          ▼
New population:                     74 individuals
```

Offspring are evaluated even if they have not undergone a variation. In the documented example execution, 74 initial evaluations and 72 in each subsequent generation were performed because the two elites retained their scores.

## 5. How does the Fitness function work?

The generation zero: original songs, have been scored by the listener depending on his tastes, but the descendants aren't score. We need an automatic way to guide evolution without asking for a new rating to the listener of each candidate.

The prototype implements a **hybrid fitness function** with three components normalized between 0 and 1:

```text
fitness = 0.70 × preference + 0.10 × validity + 0.20 × imitation
```

```mermaid
pie showData
    title Current fitness weights
    "User preference" : 70
    "Descriptor validity" : 10
    "Imitation of favorites" : 20
```

| Component | Weight | How is it obtained? |
| --- | ---: | --- |
| Preference | 70% | Estimation of the user rating using nearby musical neighbors |
| Validity | 10% | Verification of the descriptor constraints; a valid candidate receives 1 |
| Imitation | 20% | Similarity to the nearest favorite descriptor |

### 5.1. Preference: estimating the user's taste

We compare the candidate descriptor with the seed songs using a musical distance that considers the four blocks. The estimator selects the nearest neighbors and uses their ratings, giving more influence to those that are more similar.

The number of neighbors is chosen through an exploratory evaluation that leaves out one song at a time. During evolution, the set of actual ratings remains the original repertoire; the predictions for the offspring do not become new human ratings.

Once a rating between 1 and 10 is estimated, it is normalized:

```text
preference = (estimated rating - 1) / 9
```

### 5.2. Validity: checking the rules

We verify the fields, types, limits and relationships of the genotype. For example, the number of positions in a grid must be compatible with the time signature and its subdivision.

This component is currently a structural validity check, not a measure of perceptual quality. All valid candidates receive the same contribution of 0.10.

### 5.3. Imitation: preserving characteristics of favorites

We select the seeds rated at least 7/10 or belonging to the top quarter of ratings, including ties.

We compare each candidate with these references using musical distance and use the nearest reference:

```text
imitation = 1 - distance to the nearest favorite
```

Proximity to the preferred musical profile is rewarded, but the novelty of the result is not automatically checked.

### 5.4. Example of final fitness

Suppose a descendant receives an estimated rating of 8.2/10, is valid and has a similarity of 0.75 to its nearest favorite.

| Component | Value | Weight | Contribution to fitness |
| --- | ---: | ---: | ---: |
| Preference | 0.80 | 70% | 0.56 |
| Validity | 1.00 | 10% | 0.10 |
| Imitation | 0.75 | 20% | 0.15 |
| **Total** | | **100%** | **0.81** |

```text
Fitness: 0.81 points out of a maximum of 1.00

Preference   0.56   ████████████████████████████
Validity     0.10   █████
Imitation    0.15   ███████▌
```

A high fitness increases the chances of being selected. It does not mean that a person has listened to the result or that they will rate it with a specific score.


## 6. The result after the last generation

When generation 10 ends, the program filters the population to keep only the offspring born in that last round. It then performs a separate draw, weighted by fitness.

This means that the result **is not necessarily the individual with the highest score**: we want to obtain one of the evolved ideas, prioritizing those with better fitness.

```mermaid
flowchart LR
    F["Final population"] --> E["Elites born earlier"]
    F --> C["Offspring born in generation 10"]
    E --> N["Do not participate in the final draw"]
    C --> R["Weighted roulette wheel"]
    R --> O["One selected descriptor"]
```

The selected record contains its identifier, generation, parents, genotype, derived characteristics, predicted rating and fitness components. The actual user rating and the measured loudness of the offspring remain without a value: an evaluated recording does not exist yet.

Our next goal is to use this descriptor as a guide for an AI to generate a song. That stage is not part of the current evolutionary engine.

## 7. Resources for studying the process

- [Interactive simulator](simulador-musical.html): adjust the selection weights, exchange blocks between parents and experiment with the fitness components. Download both files into the same folder and open the simulator in a browser. Its values are educational; it does not run the Python engine or use the actual songs.
- `evolution.md`: overview of the operation and design decisions.
- `walkthrough.md`: technical walkthrough of an execution.
- `PROJECT_STRUCTURE.md`: module responsibilities.
- `Hybrid Evolutionary Music Composition`: design research that inspired the use of high-level descriptors and hybrid evaluation. Its proposals should not be confused with implemented features.
