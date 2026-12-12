# Music Suruba

An experimental Python project for exploring genetic algorithms applied to symbolic music composition. It is intended to evolve musical structures from prepared song data, without analyzing or downloading audio.

**Status:** the generic evolution engine has a runnable binary example; the four-block music-generation pipeline is not yet complete.

## Quickstart

From the repository root, create a virtual environment and install the dependencies:

```bash
python -m venv .venv
source .venv/bin/activate  # Git Bash on Windows: source .venv/Scripts/activate
python -m pip install -r requirements.txt
PYTHONPATH=src python -m main
PYTHONPATH=src python -m unittest discover -s tests
```

In PowerShell, activate with `.venv\Scripts\Activate.ps1`, then set `$env:PYTHONPATH = 'src'` before running the Python commands.

## Learn more

The [project structure guide](docs/PROJECT_STRUCTURE.md) explains the current files and execution flow.

## Author

[Joaquin González Budiño](https://www.linkedin.com/in/joaquin-gonzalez-budino/)

## License

The included [license text](LICENSE) is the GNU General Public License, version 3.
