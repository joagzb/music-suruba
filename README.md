# Music Suruba

An experimental Python project for exploring genetic algorithms applied to musical descriptors. The evolution pipeline uses prepared JSON and produces a descriptor, not audio.

## Quickstart

From the repository root, create a virtual environment and install the dependencies:

```bash
python -m venv .venv
source .venv/bin/activate  # Git Bash on Windows: source .venv/Scripts/activate
python -m pip install -r requirements.txt
PYTHONPATH=src python -m main path/to/rated-songs.json
PYTHONPATH=src python -m unittest discover -s tests
```

In PowerShell, activate with `.venv\Scripts\Activate.ps1`, then set `$env:PYTHONPATH = 'src'` before running the Python commands.

The dataset must be a JSON array with at least two valid, uniquely identified rated song records. `data/example.json` illustrates one record, but is not a valid dataset by itself and its feature vector needs recalculation. The command prints the selected descriptor as JSON; it does not generate audio. If no novel child survives, the run reports an error instead of returning a seed as a new composition.

## Learn more

- [Project structure and execution](docs/PROJECT_STRUCTURE.md): the evolution flow and source-file responsibilities.
- [Music adapter](src/music/musicGA.py): connects descriptor-specific behavior to the genetic algorithm.
- [Evolution engine](src/GA/ga.py): the generic generation loop.
- [Fitness evaluation](src/music/fitness/evaluation.py): scores descriptors using preference, rules, and imitation.
- [Example record](data/example.json): illustrates the input schema, but is not a runnable dataset on its own.
- [Tests](tests/): checks for the engine, descriptors, and command-line interface.

## Author

[Joaquin González Budiño](https://www.linkedin.com/in/joaquin-gonzalez-budino/)

## License

The included [license text](LICENSE) is the GNU General Public License, version 3.
