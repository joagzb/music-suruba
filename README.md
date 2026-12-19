# Music Suruba

An experimental Python project for exploring genetic algorithms applied to musical descriptors. The evolution pipeline uses prepared JSON and produces a descriptor, not audio.

## Quickstart

From the repository root, create a virtual environment and install the dependencies:

```bash
python -m venv .venv
source .venv/bin/activate  # Git Bash on Windows: source .venv/Scripts/activate
python -m pip install -r requirements.txt
PYTHONPATH=src python -m main data/songs_genotypes.json
PYTHONPATH=src python -m unittest discover -s tests
```

In PowerShell, activate with `.venv\Scripts\Activate.ps1`, then set `$env:PYTHONPATH = 'src'` before running the Python commands.

Try the bundled `data/songs_genotypes.json` or pass your own dataset path. The file must contain a JSON array with at least two valid, uniquely identified rated song records. `data/example.json` illustrates one record, but is not a valid dataset by itself and its feature vector needs recalculation.

The 12-dimensional feature vector and normalized loudness are validated as input metadata; they are not independently weighted in fitness. The program does not modify the input file.

## Learn more

- [Project structure](docs/PROJECT_STRUCTURE.md) — where each responsibility lives.
- [Evolution](docs/evolution.md) — how genetic algorithms work and how this prototype applies them to music descriptors.
- [Walkthrough](docs/walkthrough.md) — follow a run from the input JSON to the selected child.

## Author

[Joaquin González Budiño](https://www.linkedin.com/in/joaquin-gonzalez-budino/)

## License

The included [license text](LICENSE) is the GNU General Public License, version 3.
