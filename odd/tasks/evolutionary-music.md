# Evolutionary music
Branch: `prototyping`; delivery: ask-on-risk; test runner: `PYTHONPATH=src python -m unittest discover -s tests`.
Initial forecast: over 400 authored lines; implementation proceeds in reviewable units.

## Specs

- S1: “creating a wrapper about a classic generic genetic algorithm using the libraries in requirements.txt, and then we will use that algorithm in music parameters.”
- S2: “JSON seeds” — use the symbolic chromosome proposal in `.docs/Algoritmos Genéticos y Cromosomas Musicales.md`; music-specific behavior remains separate from the generic engine.

## Tasks

- T1 | S1 | inline (no writer trigger) | in progress | generic DEAP engine; RED and GREEN observed, commit pending
- T2 | S2 | inline (no writer trigger) | pending | JSON seed validation and ingestion
- T3 | S1–S2 | inline (no writer trigger) | pending | music-specific evolution and MIDI output

## Log

- L1: “start the implementation”
- L2: User selected “JSON seeds” for the first music input.
- L3: T1: `PYTHONPATH=src .venv/Scripts/python.exe -m unittest discover -s tests` passed 4 tests; native assessment medium, `under_budget`. Repository has no initial commit; existing untracked README.md and requirements.txt predate this work.
