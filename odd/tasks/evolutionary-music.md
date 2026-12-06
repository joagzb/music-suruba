# Evolutionary music
Branch: `prototyping`; delivery: ask-on-risk; test runner: `PYTHONPATH=src python -m unittest discover -s tests`.
Initial forecast: over 400 authored lines; implementation proceeds in reviewable units.

## Specs

- S1: “creating a wrapper about a classic generic genetic algorithm using the libraries in requirements.txt, and then we will use that algorithm in music parameters.”
- S2: “JSON seeds” — the later four-block genotype specification supersedes the earlier note-level representation; music-specific behavior remains separate from the generic engine.
- S3: “symbolic-only hybrid evolutionary architecture” with “Quantized 4-Block Genotype”, “Pre-Scoring Deterministic Repair” and “Tri-Modal Hybrid Fitness Function”; the full exact specification is recorded in L17.
- S4: “0 to 1 (Recommended)” — normalize the three fitness components and rescaled ratings to [0, 1].
- S5: “Create an specific file named DataContraints.py where all these ranges, min and max values, are stored as constants to be used across the project”; continuous bias and reference-derived interval variance are permitted by L32.
- S6: “yo voy a tener todos los datos de cada una de las canciones en un formato json. No se analizarán canciones aqui” — the application receives prepared song data; no audio analysis or song downloading in this project.
- S7: “The function names must be easy to follow and named as the sequence” and “I dont know how to start reading the code. There is no main.py. there is no genetic-evolution folder with the steps inside so the code is hard to follow” — make the existing genetic-algorithm flow discoverable without representing the unfinished music pipeline as complete; full request in L44.

## Tasks

- T1 | S1 | inline (no writer trigger) | complete | commit 5156012; RED and GREEN observed
- T2 | S2–S3 | inline (no writer trigger) | partial | commit 413c548; quantization for bias and variance unspecified
- T3 | S1–S3 | inline (no writer trigger) | partial | section-boundary harmony crossover verified; other blocks and phenotype expansion remain pending
- T4 | S1–S3 | inline (no writer trigger) | reopened | adapter in 74244f3 needs four-block genotype and requested selection
- T5 | S3 | inline (no writer trigger) | reopened | MIDI export bb6359e needs expanded symbolic events
- T6 | S3–S4 | inline (no writer trigger) | partial | aggregator cd5c25a; detailed metric and repair integration pending
- T7 | S3 | inline (no writer trigger) | reopened | section assembly 662e85b needs four-block expansion
- T8 | S3 | inline (no writer trigger) | partial | commit 55c83be; zero-variance fix verified; native review preflight unavailable
- T9 | S3 | inline (no writer trigger) | complete | commit f6edcb2; Euclidean rhythm generation
- T10 | S3 | inline (no writer trigger) | complete | commit 2599db0; specified WNBD calculation
- T11 | S3–S4 | inline (no writer trigger) | complete | commit cd5c25a; normalized hybrid aggregation and rating rescaling
- T12 | S3 | inline (no writer trigger) | partial | commit e21c845; timing and pitch helpers; pre-scoring integration remains pending
- T13 | S3 | inline (no writer trigger) | complete | commit f4d66ce; validate micro-GA configuration
- T14 | S5 | inline (no writer trigger) | partial | commit fe8a70d; risk item 3; native review preflight blocked on provider selection schema
- T15 | S3–S6 | inline (no writer trigger) | complete | commit 433ff17; select rated reference subset independently of JSON record shape
- T16 | S1, S7 | inline (no writer trigger) | in progress | generic demo and named steps independently verified; commit pending

## Log

- L1: “start the implementation”
- L2: User selected “JSON seeds” for the first music input.
- L3: T1: `PYTHONPATH=src .venv/Scripts/python.exe -m unittest discover -s tests` passed 4 tests; native assessment medium, `under_budget`. Repository has no initial commit; existing untracked README.md and requirements.txt predate this work.
- L4: T1 committed as 5156012; pre-existing untracked files were not included. Starting T2.
- L5: T2 RED: seed test import failed before implementation. GREEN: four seed tests and eight total tests pass. Seed documentation is in ignored `.docs/seed-input.md`.
- L6: T2 committed as 1d1d6f0; native assessment medium, `under_budget`. Starting T3.
- L7: Split T3 into musical operators, evolution integration, and MIDI export so each can be verified as a coherent unit. Operators: RED import failure; three focused tests and eleven total tests pass.
- L8: T3 committed as 79a8861; native assessment medium, `under_budget`. Starting T4.
- L9: T4 adapter accepts a caller-supplied fitness function; RED import failure followed by three focused and fourteen total passing tests. Automatic fitness and tonal repair remain unimplemented.
- L10: T4 committed as 74244f3; native assessment medium, `under_budget`. Starting T5; the remaining scoring and assembly work is T6.
- L11: T5 RED import failure; two MIDI round-trip/overwrite tests and sixteen total tests pass. Export supports a single section and maj/min/dim triads; existing files are not overwritten.
- L12: T5 committed as bb6359e; native assessment medium, `under_budget`. T6 needs a decision on whether initial fitness should be a simplified baseline or the research-oriented metrics; the documents do not specify complete implementations for all metrics or the repetition penalty.
- L13: User selected “Research fidelity”: “Resolve the detailed musical metrics and penalty definitions before implementing the scorer.” Read-only research launched. Section assembly is independent and tracked as T7.
- L14: T7 RED import failure; two focused and eighteen total tests pass. Sections are assembled in caller-supplied order; differing global metadata is rejected rather than discarded.
- L15: T7 committed as 662e85b; native assessment medium, `under_budget`. T6 research remains in progress.
- L16: PIEC full text at https://mx.nthu.edu.tw/~ckting/pubs/isj2015.pdf could not be retrieved over HTTP or HTTPS. Existing documentation does not specify complete scoring formulas or repetition penalty. Research notes: `.docs/fitness-research.md`. Awaiting the paper or its relevant sections.
- L17: User replaced the earlier note-level direction with the following exact specification:

````
We are implementing the **symbolic-only hybrid evolutionary architecture** (not raw audio DSP features like MFCC/ZCR/RMS/tempograms). Use the following exact **Chromosome Representation** and **Fitness Scorer** specifications:

---

### 1. Chromosome Representation (Quantized 4-Block Genotype)
Avoid flat MIDI note lists or unconstrained floats. Use 4 discrete, quantized blocks:

- **Block A — Macrostructure &amp; Affect:**
  - `pitch_class`: int `0..11` (C=0 to B=11)
  - `mode`: `{0, 1}` (0=minor, 1=major)
  - `bpm_q`: int `65..165`
  - `form_pattern`: `{"AABA", "ABAB", "AA'BA"}`
  - `register_band`: `{"B", "M", "A"}` (low, mid, high)
  - `dyn_arc`: global volume envelope
- **Block B — Harmonic Grammar:**
  - Bar-by-bar sequence of `(degree, quality, ext)` where `degree` ∈ `I..VII`, `quality` ∈ `{"M", "m", "dim"}`, `ext` ∈ `{"none", "7"}`, plus `cadence_type` ∈ `{"authentic_V_I_or_V_i", "deceptive_V_vi"}`, derived via CFG / Markov rules conditioned on scale and mode.
- **Block C — Rhythmic Generators (Euclidean):**
  - `(k_mel, n_grid)`, `(k_bass, n_grid)`, and circular rotations `rot`
  - `n_grid` ∈ `{8, 12, 16}`, pulses `k` ∈ `[2, n_grid - 1]`, `rot` ∈ `0..n_grid - 1`
  - Expanded via Bjorklund's algorithm in O(n), with MIDI velocities assigned from a hierarchical metric-weight table (strong vs. weak beats).
- **Block D — Melodic Contour &amp; Timbre:**
  - `contour_vector` per phrase with directions ∈ `{-2, -1, 0, +1, +2}`
  - `interval_var_target`
  - `chord_tone_bias` ∈ `[0.5, 0.9]`
  - `timbre_patch` (General MIDI program)
  - Pitch instantiation uses `stepSize = 1` semitone within the active scale, prioritizing triad tones on strong beats.

**Operators &amp; Expansion:**
- **Crossover:** N-point crossover restricted strictly to complete chord and section boundaries (never split chords or mismatch `rot` with `n_grid`).
- **Phenotypic Serialization:** Export symbolic events (`start, duration, pitch, velocity, channel`) using `pretty_midi`.
- **Micro-GA Selection (`N = 30`):** Forrest Sigma Scaling (`f'_i = max(0, 1 + (f_i - f_mean) / (c * sigma))` with `c = 2`, and `f'_i = 1` if `sigma = 0`) + Stochastic Universal Sampling (SUS) + elitism (`k = 1` or `2`), `p_c` ∈ `[0.70, 0.85]`, `p_m` ∈ `[1/L, 1/sqrt(L)]`.

---

### 2. Pre-Scoring Deterministic Repair
Before computing fitness on any offspring phenotype:
- Snap any out-of-scale or unresolved dissonant pitch to the nearest diatonic scale degree or active chord tone.
- Keep all note onsets/durations snapped to the quantization grid (`n_grid`).

---

### 3. Tri-Modal Hybrid Fitness Function (Normalized to [3])

```

F\_total(x) = w\_int \* S\_hat\_IEC(x) + w\_reg \* C\_reglas(x) + w\_imi \* M\_imitacion(x)

```
where `w_int + w_reg + w_imi = 1` (baseline weights: `w_int = 0.40`, `w_reg = 0.30`, `w_imi = 0.30`).

#### A. Rule-Based Layer: `C_reglas(x)`
1. **Harmonic &amp; Tonal Tension (`Midi Miner` / Chew's Spiral Array CoE):**
   - Over duration-weighted sliding windows (half-note default), compute:
     - *Cloud Diameter* (internal dissonance)
     - *Cloud Momentum* (harmonic movement between windows)
     - *Tensile Strain* (Euclidean distance to tonal center)
     - Shannon entropy `H(X) = -sum(p(x) * log(p(x)))`
   - Penalize sustained tonal drift when the mean *Tensile Strain* ratio exceeds `2.0` vs. the adjacent window for 4 consecutive blocks—except at section transitions followed by cadential resolution.
2. **Rhythmic Coherence &amp; Groove (WNBD / `SynPy` &amp; `MusPy`):**
   - For consecutive strong beats `e_i, e_{i+1}` (unit duration) and note onset `x` in `[e_i, e_{i+1})`:
     - `T(x) = min(d(x, e_i), d(x, e_{i+1}))`
     - `WNBD = (1 / n) * sum(D(x))`
     - `D(x) = 0` if note lands on `e_i`; `D(x) = 2 / T(x)` if off-beat, crosses `e_{i+1}`, and ends `&lt;= e_{i+2}`; `D(x) = 1 / T(x)` otherwise.
   - Apply a style-matched band-pass filter to WNBD while penalizing high Empty Beat Rate (EBR) and pulse-consistency collapse (`MusPy`).

#### B. Imitation-Based Layer: `M_imitacion(x)`
- Reference subset `R_top`: tracks rated in the top quartile or `&gt;= 7/10`.
- **PIEC &amp; Muse:** Evaluate intra-phrase and inter-phrase ascending/descending contour alignment, Note Variance (NV), Interval Variance (IV), and Arrangement Rules (RA). If only aggregate descriptors exist for a reference track, use an exponential probabilistic evaluation with configurable parameter `m`.
- **Distributional Metrics (`mgeval` &amp; `MusPy`):** Extract pitch count/entropy, pitch-class transition matrix, average IOI, note-length transition matrix (NLTM), Pitch Consonance Score (PCS), and Chord-Tone to Non-Chord-Tone Ratio (CTnCTR). Compare inter-set vs. intra-set KDE overlap area and Kullback-Leibler Divergence (KLD) against `R_top` to catch pitch overflow or rhythmic collapse.

#### C. Interactive Layer: `S_hat_IEC(x)`
- At `t = 0`: user ratings (`1..10`) across 30 tracks rescaled to `[3]`.
- Subsequent generations: a lightweight **surrogate model** (MLP or supervised regressor trained on a **24-descriptor symbolic vector per voice**: note density, rhythmic variety, melodic direction, CoE tension, WNBD, and tonal profile) scores candidates autonomously for 3–5 generations before pausing to query the user on 5–6 diverse, high-predicted-fitness candidates.
````
- L18: T8 RED import failure; five focused and 23 total tests pass. `[3]` normalization in S3 needs clarification before scorer implementation.
- L19: T9 RED import failure; all allowed grid/pulse combinations, rotation and validation are covered; three focused and 26 total tests pass.
- L20: T8 committed as 336f7ff and T9 as f6edcb2; combined native assessment medium, `under_budget`. Starting the explicitly specified WNBD calculation independent of normalization.
- L21: T10 RED import failure; four focused and 30 total tests pass for the user-provided WNBD expression. Its larger band-pass/fitness integration is not implemented.
- L22: T10 committed as 2599db0; native assessment medium, `under_budget`. Normalization `[3]` is ambiguous and requires a user decision before implementing the combined scorer.
- L23: User selected “0 to 1 (Recommended)” for all three fitness components and rescaled ratings. Starting T2 four-block genotype work.
- L24: T2 four-block validation: RED import failure, then five focused and 35 total passing tests. The JSON loader test was added with its implementation, so its independent RED was not observed. Bias and variance quantization steps remain unspecified; T2 remains partial. Input shape assumptions are documented in `.docs/genotype-format.md`.
- L25: T2 partial implementation committed as 413c548; native assessment medium, `under_budget`. Starting T11, independent of the detailed component metrics.
- L26: T11 RED import failure followed by three focused and 38 total passing tests. The aggregator accepts already-computed normalized scores; individual rule, imitation, and interactive models remain unimplemented.
- L27: T11 committed as cd5c25a; native assessment medium, `under_budget`. Independent dependency research launched; starting timing-grid repair.
- L28: T12 timing and pitch helper RED import failures followed by five focused and 43 total passing tests. Pitch repair relies on the caller to identify unresolved dissonance; integration before scoring remains pending.
- L29: T12 partial implementation committed as e21c845; native assessment medium, `under_budget`. Starting micro-GA parameter validation; mutation is specified per gene and must not be conflated with DEAP's per-individual variation probability.
- L30: T13 RED import failure followed by two focused and 45 total passing tests. Dependency research notes are in `.docs/fitness-research.md`.
- L31: T13 committed as f4d66ce; native assessment medium, `under_budget`. Four-block bias and interval-variance quantization steps are unspecified; user input is required before claiming that genotype fields are quantized.
- L32: User request verbatim:

````
Since these values are **implementation choices** rather than paper specifications, you can reply to Codex with something like:

&gt; The paper does not specify quantization steps for `chord_tone_bias` or `interval_var_target`, nor a numeric range for `interval_var_target` (only `chord_tone_bias` ∈ `[0.5, 0.9]` and `stepSize = 1` semitone for pitch instantiation are defined).

&gt; For implementation, please:

1. Keep `chord_tone_bias` in `[0.5, 0.9]` with a `0.05` discrete step (matching the `0.05` step convention used in the companion notes), **or** leave it continuous/unquantized in `[0.5, 0.9]`.
2. Define `interval_var_target` either as a discrete max-leap cap in semitones (e.g., `1..7` with step `1`, matching the `≤ 7` semitone leap bound) or as a target interval variance derived from the reference repertoire `R_top`. . Create an specific file named DataContraints.py where all these ranges, min and max values, are stored as constants to be used across the project
````
- L33: Chosen permitted options: continuous bounded `chord_tone_bias` (preserves current behavior) and reference-derived interval variance (keeps variance distinct from a maximum leap). No numerical upper bound or variance estimator is specified; reference derivation remains pending.
- L34: T14 RED import failure; focused checks and 48-test suite pass. Independent verifier compared 765 cases per revision to f4d66ce, then identified missing rotation and interactive ranges. One correction added them and regression tests; targeted recheck passed 183 differential cases per revision. Whole feature remains incomplete.
- L35: T14 committed as fe8a70d; native assessment high (item 3). The committed-only review preflight requested `gentle-ai.review-intended-untracked-selection/v1` for the pre-existing untracked README.md and requirements.txt, but provided no JSON shape; `review status --help` did not specify one. No START or consent was invoked. Review remains unavailable pending a valid provider-issued selection capture.
- L36: User clarification verbatim: “yo voy a tener todos los datos de cada una de las canciones en un formato json. No se analizarán canciones aqui”. JSON input schema for those prepared song records has not yet been provided.
- L37: T15 RED import failure followed by three focused and 51 total passing tests. The top quartile uses at least `ceil(n/4)` entries and includes ties; results also include every rating ≥7. This is a documented cutoff convention, not a claim about a specific paper's quantile estimator.
- L38: T15 committed as 433ff17; native assessment medium, `under_budget`. Mapping prepared song records to genotypes requires the user's JSON example/schema; no audio ingestion was added.
- L39: Installed Ruff and mypy verified. Style and annotation normalization passed Ruff, strict mypy with `import-untyped` suppressed, and 51 tests. Independent style verification reproduced a pre-existing S3 bug: equal decimal scores scaled to 0.5. Added a failing regression test, corrected population standard-deviation calculation, and observed all 51 tests pass; independent verification pending.
- L40: Independent sigma verification found the first fix changed unequal-score selection. Added its regression probes, observed RED, then limited the correction to exactly equal scores and restored the prior unequal-score calculation. Focused 8 tests, full 54 tests, Ruff and strict mypy (untyped-import diagnostics suppressed) passed; targeted verifier recheck passed 61 labeled probes per revision.
- L41: T8 correction committed as 55c83be; native assessment high (item 3). Preflight returned `intended_untracked_selection_required` for pre-existing LICENSE, README.md, and requirements.txt, without a usable selection JSON shape; no START or consent was invoked. Review remains unavailable pending a valid provider-issued selection capture.
- L42: Four-block crossover requires section boundaries, but the supplied genotype has a form pattern and bar sequence without a mapping between sections and bar ranges. Awaiting a decision on that mapping before inventing cut locations.
- L43: User selected “Explicit boundaries (Recommended)”: “The JSON supplies each section’s start and end bars; sections can have different lengths.” Starting T3 with explicit, contiguous bar ranges; existing genotype validation is preserved.
- L44: User request verbatim:

````
The function names must be easy to follow and named as the sequence Selection #
In each generation, the algorithm evaluates the fitness of each individual in the population using a problem-specific fitness function. It then selects a subset of the population to serve as parents for the next generation. Common selection methods include tournament selection, where a fixed number of individuals compete based on their fitness, and fitness-proportionate selection, where individuals are chosen with a probability proportional to their relative fitness.

Crossover #
Selected parents are paired up to produce offspring through the crossover operator. Crossover involves exchanging genetic material between the parents to create new individuals. The most common crossover technique is single-point crossover, where a random point is chosen, and the genes beyond that point are swapped between the parents. Other variations include multi-point crossover and uniform crossover.

Mutation #
After crossover, the offspring undergo mutation, where individual genes are randomly altered with a small probability. Mutation introduces new genetic diversity into the population, preventing premature convergence and allowing the algorithm to explore new regions of the search space. In binary representations, mutation typically involves flipping bits.

Replacement #
The newly created offspring are then used to replace a portion of the existing population. Common replacement strategies include generational replacement, where the entire population is replaced by the offspring, and steady-state replacement, where only a few individuals are replaced in each generation.

The process of selection, crossover, mutation, and replacement continues for a specified number of generations or until a termination criterion is met, such as finding a satisfactory solution or reaching a computational budget. Steps #
Initialize the population
Create an empty population array
For each individual in the population size:
Generate a random string of genes
Add the individual to the population array
Evaluate the fitness of each individual in the population
For each individual in the population:
Calculate the fitness value using the problem-specific fitness function
Store the fitness value in the fitness array
While the termination criterion is not met:
Select parents from the population
Choose a selection method (e.g., tournament selection or fitness-proportionate selection)
Select a subset of individuals as parents based on their fitness
Create offspring through crossover
Pair up the selected parents
For each pair of parents:
If a random number is less than the crossover probability:
Apply crossover to create two offspring
Else:
Copy the parents as offspring without crossover
Apply mutation to the offspring
For each offspring:
For each gene in the offspring:
If a random number is less than the mutation probability:
Mutate the gene (e.g., flip the bit)
Replace a portion of the population with the offspring
Choose a replacement strategy (e.g., generational or steady-state)
Replace individuals in the population with the offspring based on the chosen strategy
Evaluate the fitness of the new individuals in the population
For each new individual in the population:
Calculate the fitness value using the problem-specific fitness function
Store the fitness value in the fitness array
Return the best solution found in the population . I dont know how to start reading the code. There is no main.py. there is no genetic-evolution folder with the steps inside so the code is hard to follow
````
- L45: T3 section-boundary harmony crossover RED import failure; three focused and 57 total tests pass, Ruff passes, and strict mypy passes with untyped-import diagnostics suppressed. The helper swaps only complete harmony sections; tonal validity, other genotype blocks and phenotype expansion remain pending. Explicit range shape documented in ignored `.docs/genotype-format.md`.
- L46: T3 partial crossover committed as 23c903e; native assessment medium, `under_budget`. Starting T16; the existing `evolution` package will expose the named stages without renaming the public `evolve` function.
- L47: T16 RED: `evo_music.main` and named step imports did not exist. The existing engine sequence test passed before refactoring. Added `main.py` as a binary demonstration and named evolution stages while retaining DEAP's variation helper. Three focused and 60 total tests pass; Ruff and strict mypy pass with untyped-import diagnostics suppressed. Independent verification pending (risk item 3: shared engine).
- L48: T16 verifier found the demo silently ignored arguments. Regression tests observed RED for unknown options and `--help`; one correction added argparse at the module entry point. Targeted recheck passed for errors, help, no-argument output, in-process RNG restoration, and existing engine behavior. All 63 tests, Ruff and strict mypy passed; mypy untyped-import diagnostics remain suppressed.
