# Evolutionary music
Branch: `prototyping`; delivery: ask-on-risk; test runner: `PYTHONPATH=src python -m unittest discover -s tests`.
Initial forecast: over 400 authored lines; implementation proceeds in reviewable units.

## Specs

- S1: “creating a wrapper about a classic generic genetic algorithm using the libraries in requirements.txt, and then we will use that algorithm in music parameters.”
- S2: “JSON seeds” — use the symbolic chromosome proposal in `.docs/Algoritmos Genéticos y Cromosomas Musicales.md`; music-specific behavior remains separate from the generic engine.

## Tasks

- T1 | S1 | inline (no writer trigger) | complete | commit 5156012; RED and GREEN observed
- T2 | S2 | inline (no writer trigger) | complete | commit 1d1d6f0; RED and GREEN observed
- T3 | S1–S2 | inline (no writer trigger) | complete | commit 79a8861; RED and GREEN observed
- T4 | S1–S2 | inline (no writer trigger) | in progress | connect seed chromosomes to evolution and fitness
- T5 | S2 | inline (no writer trigger) | pending | assemble and export MIDI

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
