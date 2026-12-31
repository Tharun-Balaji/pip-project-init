"""Initialize a Python project: venv, Black, isort, Flake8, .gitignore, git.

Usage:
    python init_project.py "C:\\path\\to\\project"
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

PACKAGES = ["black", "isort", "flake8"]
CONFIG = Path(__file__).resolve().with_name("tools_config.toml")
FLAKE8 = CONFIG.with_name("flake8_config.ini")
FREEZE = CONFIG.with_name("freeze.ps1")
README = CONFIG.with_name("readme_template.md")
GITIGNORE = CONFIG.with_name("gitignore_template.txt")


class Args(argparse.Namespace):
    """Command-line arguments."""

    path: str


def run(*args: str | Path, capture: bool = False) -> subprocess.CompletedProcess[str]:
    """Print a command, run it, and stop on failure."""
    command = [str(arg) for arg in args]
    print(">", " ".join(command), flush=True)
    return subprocess.run(command, check=True, capture_output=capture, text=True)


def venv_python(project: Path) -> Path:
    """Return the project's venv Python, creating .venv if there is none."""
    exe = Path("Scripts/python.exe") if os.name == "nt" else Path("bin/python")
    for name in (".venv", "venv"):
        if (project / name / exe).exists():
            print(f"Found existing virtual environment: {name}")
            return project / name / exe
    print("No virtual environment found, creating .venv")
    run(sys.executable, "-m", "venv", project / ".venv")
    return project / ".venv" / exe


def check_pip(python: Path) -> None:
    result = subprocess.run(
        [str(python), "-m", "pip", "--version"], capture_output=True
    )
    if result.returncode != 0:
        sys.exit(
            f"Error: pip is not available for {python}\n"
            "Delete the project's venv folder and reinstall Python with pip."
        )


def read_text(path: Path) -> str:
    data = path.read_bytes()
    # Windows PowerShell's ">" writes UTF-16
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16")
    return data.decode("utf-8-sig")


def backup(path: Path) -> None:
    if path.exists():
        shutil.copy2(path, path.with_name(path.name + ".bak"))
        print(f"Backed up {path.name} to {path.name}.bak")


def write_pyproject(project: Path) -> None:
    """Copy the config file to the project as pyproject.toml."""
    target = project / "pyproject.toml"
    if target.exists():
        print("pyproject.toml already exists, so it was left unchanged.")
        return
    shutil.copy(CONFIG, target)
    print("Copied settings to pyproject.toml")


def write_flake8(project: Path) -> None:
    """Copy the Flake8 config to the project as .flake8."""
    target = project / ".flake8"
    if target.exists():
        print(".flake8 already exists, so it was left unchanged.")
        return
    shutil.copy(FLAKE8, target)
    print("Copied settings to .flake8")


def add_freeze_script(project: Path) -> None:
    """Copy freeze.ps1 and make sure requirements.txt exists for it."""
    requirements = project / "requirements.txt"
    if not requirements.exists():
        requirements.touch()
        print("Created an empty requirements.txt")

    target = project / "freeze.ps1"
    if target.exists():
        print("freeze.ps1 already exists, so it was left unchanged.")
        return
    shutil.copy(FREEZE, target)
    print("Copied freeze.ps1")


def write_readme(project: Path) -> None:
    """Create a starter README.md named after the project folder."""
    target = project / "README.md"
    if target.exists():
        print("README.md already exists, so it was left unchanged.")
        return
    text = read_text(README).replace("{project_name}", project.name)
    target.write_text(text, encoding="utf-8")
    print("Created README.md")


def update_requirements(project: Path, python: Path) -> None:
    path = project / "requirements-dev.txt"
    lines = read_text(path).splitlines() if path.exists() else []

    frozen = run(python, "-m", "pip", "freeze", capture=True)
    pins = {
        line.split("==")[0].lower(): line
        for line in frozen.stdout.splitlines()
        if "==" in line
    }
    for package in PACKAGES:
        pattern = re.compile(rf"^\s*{package}\s*($|[\[=<>~!;@#])", re.IGNORECASE)
        lines = [line for line in lines if not pattern.match(line)]
        lines.append(pins[package])

    backup(path)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Pinned:", ", ".join(pins[package] for package in PACKAGES))


def update_gitignore(project: Path) -> None:
    path = project / ".gitignore"
    old = read_text(path).splitlines() if path.exists() else []
    new = [line for line in read_text(GITIGNORE).splitlines() if line not in old]
    if new:
        backup(path)
        path.write_text("\n".join(old + new) + "\n", encoding="utf-8")
        print(f"Added {len(new)} lines to .gitignore")
    else:
        print(".gitignore is already up to date")


def commit_project(project: Path) -> None:
    """Create a git repo if needed and commit the project setup."""
    if not shutil.which("git"):
        print("Git is not installed, skipping.")
        return

    git = ["git", "-C", str(project)]
    check = subprocess.run(
        git + ["rev-parse", "--is-inside-work-tree"], capture_output=True
    )
    if check.returncode != 0:
        # New repo: commit everything that .gitignore allows
        run(*git, "init")
        files = ["."]
    else:
        # Existing repo: commit only the files this script manages
        print("Git repository already initialized.")
        names = [
            ".gitignore",
            "requirements-dev.txt",
            "pyproject.toml",
            ".flake8",
            "freeze.ps1",
            "README.md",
        ]
        files = [name for name in names if (project / name).exists()]

    run(*git, "add", "--", *files)
    changed = subprocess.run(git + ["diff", "--cached", "--quiet", "--", *files])
    if changed.returncode == 0:
        print("Nothing new to commit.")
        return

    try:
        run(*git, "commit", "-m", "Project initialized", "--", *files)
    except subprocess.CalledProcessError:
        print(
            "Warning: commit failed. If git asked who you are, set "
            "user.name and user.email with git config, then run again."
        )


def step(number: int, message: str) -> None:
    """Print a numbered progress log."""
    print(f"\n[{number}/9] {message}", flush=True)


def main() -> None:
    # Read the project folder path from the command line
    parser = argparse.ArgumentParser(
        description=(
            "Initialize a Python project: venv, Black, "
            "isort, Flake8, .gitignore, git."
        )
    )
    parser.add_argument("path", help="path to the project folder")
    args = parser.parse_args(namespace=Args())
    project = Path(args.path.strip('"')).expanduser().resolve()

    # Step 1: make sure the template files are next to this script
    step(1, "Checking template files")
    for file in (CONFIG, FLAKE8, FREEZE, README, GITIGNORE):
        if not file.is_file():
            sys.exit(f"Error: {file.name} is missing next to the script.")

    # Step 2: create the project folder (does nothing if it exists)
    step(2, f"Preparing project folder: {project}")
    project.mkdir(parents=True, exist_ok=True)

    # Step 3: reuse the project's venv, or create one
    step(3, "Checking virtual environment")
    python = venv_python(project)

    # Step 4: pip is needed for every install below
    step(4, "Checking pip")
    check_pip(python)

    # Step 5: install the latest versions into the venv
    step(5, "Installing " + ", ".join(PACKAGES))
    run(python, "-m", "pip", "install", "--upgrade", *PACKAGES)

    # Step 6: record the installed versions, taken from pip freeze
    step(6, "Updating requirements-dev.txt")
    update_requirements(project, python)

    # Step 7: create .gitignore or add the missing lines
    step(7, "Updating .gitignore")
    update_gitignore(project)

    # Step 8: save the Black and isort settings
    step(8, "Adding config files, freeze.ps1 and README.md")
    write_pyproject(project)
    write_flake8(project)
    add_freeze_script(project)
    write_readme(project)

    # Step 9: commit the result, only when git is installed
    step(9, "Committing with git")
    commit_project(project)

    if (project / ".isort.cfg").exists():
        print("Warning: .isort.cfg exists and overrides pyproject.toml for isort.")

    print("\nDone. To format the project, run these from its folder:")
    print(f'  "{python}" -m isort .')
    print(f'  "{python}" -m black .')
    print("To check for problems:")
    print(f'  "{python}" -m flake8')


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(f"Command failed with exit code {error.returncode}.")
