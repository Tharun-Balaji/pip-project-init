# pip-project-init

A helper script for initializing Python projects that use **pip**.

> **Use it for pip projects only, not uv projects.** It installs with pip and writes
> `requirements-dev.txt`; it doesn't manage `uv.lock` or uv dependencies.

## What it does

1. Creates the project folder and `.venv` if needed
2. Checks that pip is available
3. Installs the latest Black, isort and Flake8
4. Pins their versions in `requirements-dev.txt`
5. Creates or extends `.gitignore`
6. Copies the settings to `pyproject.toml` and `.flake8` (never overwrites them)
7. Adds `freeze.ps1`, and an empty `requirements.txt` if missing
8. Creates a starter `README.md` if the project has none
9. Commits as "Project initialized" if Git is installed

In an existing Git repository, only files the script manages are committed.

## Requirements

- Python 3 with pip
- Internet access to download packages
- Git (optional)

## Usage

```
python init_project.py "C:\path\to\project"
python init_project.py --help
```

On macOS or Linux, use `python3`.

## Configuration

Edit these before running the script:

- `tools_config.toml`: Black and isort settings
- `flake8_config.ini`: Flake8 settings
- `readme_template.md`: starter README for new projects
- `gitignore_template.txt`: entries for `.gitignore`

## Formatting your code

Activate the project's virtual environment, then run:

```
python -m isort .
python -m black .
python -m flake8
```

## Rebuilding requirements.txt (Windows)

Add your app's packages to `requirements.txt`, then run this from the project folder:

```
powershell -ExecutionPolicy Bypass -File .\freeze.ps1
```

It installs them into a clean temporary environment and rewrites `requirements.txt`
with pinned versions, so dev-only packages are left out. Progress is logged to `freeze.log`.

## Tested on

Linux. Windows and macOS are supported by the code but not yet tested.
