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
7. Commits as "Project initialized" if Git is installed

In an existing Git repository, only the four files it manages are committed.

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
- `gitignore_template.txt`: entries for `.gitignore`

## Formatting your code

Activate the project's virtual environment, then run:

```
python -m isort .
python -m black .
python -m flake8
```

## Tested on

Linux. Windows and macOS are supported by the code but not yet tested.
