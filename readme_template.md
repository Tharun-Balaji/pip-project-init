# {project_name}

## Getting started (Windows)

Create the virtual environment if it isn't there, activate it and install packages:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt -r requirements-dev.txt
```

On macOS or Linux, use `python3 -m venv .venv` and `source .venv/bin/activate`.

## Adding a package

Add its name to `requirements.txt`, then install it:

```powershell
python -m pip install -r requirements.txt
```

## Before committing

```powershell
python -m isort .
python -m black .
python -m flake8
```

## Pinning versions (Windows)

```powershell
powershell -ExecutionPolicy Bypass -File .\freeze.ps1
```

This rewrites `requirements.txt` without dev tools and logs to `freeze.log`.

## Files

- `requirements.txt`: packages the app needs
- `requirements-dev.txt`: formatting and linting tools
- `pyproject.toml`: Black and isort settings
- `.flake8`: Flake8 settings
