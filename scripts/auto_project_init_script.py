#!/usr/bin/env python3
"""
Initialization Script for Lab Advanced Template.

This script customizes the project based on user input and removes template-specific placeholders.
It handles:
- User input via CLI flags or interactive prompts.
- Variable replacement in configuration files.
- Directory renaming and import updates.
- README customization.
- Link check configuration.
"""

import argparse
import json
import re
import shutil
from argparse import Namespace
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    from typing import LiteralString
except ImportError:
    # Workaround for python<3.11
    LiteralString = str

# --- Constants ---
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Placeholders (These will be updated by the script itself after the first run)
PLACEHOLDER_PACKAGE_NAME = "specprune"
PLACEHOLDER_IMPORT_NAME = "specprune"
PLACEHOLDER_PROJECT_NAME = "Bioacoustics spectral gating"
PLACEHOLDER_README_PROJECT_NAME = "Bioacoustics spectral gating"
PLACEHOLDER_DESCRIPTION_TOML = "This repository contains code for our spectral gating method that removes small components in the spectral domain before reconstructing the signal. It also contains code for competing methods and evaluating on the NOIZEUS birdsong dataset"
PLACEHOLDER_DESCRIPTION_README = "[Provide a brief, one-sentence description of your project here.]"
PLACEHOLDER_PYTHON_VERSION = "3.11"
PLACEHOLDER_AUTHOR = "Author"
PLACEHOLDER_EMAIL = "- [Author] Julien Boussard [Email] julien.boussar@mila.quebec"
PLACEHOLDER_CONDA_ENV = null

DEFAULT_PYTHON_VERSION = "3.11"
VALID_PYTHON_VERSIONS = ["3.11", "3.12", "3.13", "3.14"]
DEFAULT_INSTALL_ENV = "poetry"
VALID_INSTALL_ENVS = ["poetry", "conda"]

# Files to modify
PYPROJECT_TOML = PROJECT_ROOT / "pyproject.toml"
README_MD = PROJECT_ROOT / "README.md"
ENVIRONMENT_YML = PROJECT_ROOT / "environment.yml"
INIT_MARKER_FILE = PROJECT_ROOT / "scripts" / ".init_completed"

# --- Helper Functions ---


def prompt_user(prompt: str, default: Optional[str] = None, choices: Optional[List[str]] = None) -> str | None:
    """
    Prompts the user for input, with optional default and validation.

    Args:
        prompt: The text to display to the user.
        default: The default value to return if the user enters nothing.
        choices: A list of valid choices. If provided, input is validated against this list.

    Returns:
        The user's input or the default value.
    """
    while True:
        prompt_text = f"{prompt}"
        if default:
            prompt_text += f" - [{default}]"
        if choices:
            prompt_text += f" - Available choices: ({', '.join(choices)})"
        prompt_text += ": "

        value = input(prompt_text).strip()

        if not value and default:
            return default

        if not value and not default:
            print("Value is required.")
            continue

        if choices and value not in choices:
            print(f"Invalid choice. Must be one of: {', '.join(choices)}")
            continue

        return value


def update_pyproject_toml(
    filepath: Path,
    package_name: str,
    description: str,
    author: str,
    email: str,
    python_version: str,
    dry_run: bool,
) -> None:
    """
    Updates pyproject.toml with project metadata.

    Args:
        filepath: Path to pyproject.toml.
        package_name: The new package name.
        description: Project description.
        author: Author name.
        email: Author email.
        python_version: Python version string.
        dry_run: If True, prints changes without writing to file.
    """
    if not filepath.exists():
        print(f"Warning: File not found: {filepath}")
        return

    content = filepath.read_text(encoding="utf-8")

    # Basic replacements
    # Note: Using regex for more robust replacement where simple string replace might be ambiguous

    # Update name = "core" -> name = "package_name"
    # We look for name = "core" specifically in the [project] section usually at the top
    content = re.sub(
        pattern=f'name = "{PLACEHOLDER_PACKAGE_NAME}"', repl=f'name = "{package_name}"', string=content, count=1
    )

    # Update description
    content = re.sub(
        pattern=f'description = "{PLACEHOLDER_DESCRIPTION_TOML}"',
        repl=f'description = "{description}"',
        string=content,
        count=1,
    )

    # Update authors
    # authors = [{ name = "Your Name", email = "you@example.com" }]
    new_authors = f'authors = ["{author} <{email}>"]'
    content = re.sub(pattern=r"authors = \[.*]", repl=new_authors, string=content, count=1)

    # Update python version
    # requires-python = ">=3.12,<3.13"
    # We assume the user provides "3.12", we want ">=3.12,<3.13" logic or just update the base
    # For simplicity, let's try to construct the range if it matches X.Y format
    match = re.match(pattern=r"(\d+)\.(\d+)", string=python_version)
    if match:
        major, minor = map(int, match.groups())
        next_minor = minor + 1
        new_requires = f'python = ">={major}.{minor},<{major}.{next_minor}"'
        content = re.sub(pattern=r'python = ".*"', repl=new_requires, string=content, count=1)

    # Update tool.poetry packages
    # packages = [
    #     { include = "core", from = "src" }
    # ]
    content = content.replace(f'include = "{PLACEHOLDER_PACKAGE_NAME}"', f'include = "{package_name}"')

    # Update black target-version
    new_target_version = f'target-version = ["py{python_version.replace(".", "")}"]'
    content = re.sub(pattern=r"target-version = .*", repl=new_target_version, string=content, count=1)

    if dry_run:
        print(f"[Dry Run] Would update {filepath} with project metadata.")
    else:
        filepath.write_text(data=content, encoding="utf-8")
        print(f"Updated {filepath}")


def rename_package_directory(package_name: str, dry_run: bool) -> None:
    """
    Renames src/core to src/<package_name> and updates imports.

    Args:
        package_name: The new name for the package directory.
        dry_run: If True, prints changes without moving files or updating imports.
    """
    src_previous = PROJECT_ROOT / "src" / PLACEHOLDER_PACKAGE_NAME
    src_new = PROJECT_ROOT / "src" / package_name

    if not src_previous.exists():
        print(f"Warning: {src_previous} does not exist. Skipping rename.")
        return

    if dry_run:
        print(f"[Dry Run] Would rename {src_previous} to {src_new}")
    else:
        shutil.move(src=src_previous, dst=src_new)
        print(f"Renamed {src_previous} to {src_new}")

    # Update imports in all .py files
    # We need to walk through the project and replace "from my_awesome_project" with "from package_name"
    # and "import my_awesome_project" with "import package_name"

    # Directories to skip
    skip_dirs = {".git", ".venv", "__pycache__", ".nox", ".idea"}

    for file_path in PROJECT_ROOT.rglob("*.py"):
        # Check if any part of the path is in skip_dirs
        if any(part in skip_dirs for part in file_path.parts):
            continue

        # Skip this script itself to avoid self-modification during this step
        if file_path.resolve() == Path(__file__).resolve():
            continue

        content = file_path.read_text(encoding="utf-8")

        # Simple replacements for imports
        # This is a basic heuristic and might need refinement for complex cases
        new_content = content.replace(f"from {PLACEHOLDER_IMPORT_NAME}", f"from {package_name}")
        new_content = new_content.replace(f"import {PLACEHOLDER_IMPORT_NAME}", f"import {package_name}")

        if content != new_content:
            if dry_run:
                print(f"[Dry Run] Would update imports in {file_path}")
            else:
                file_path.write_text(data=new_content, encoding="utf-8")
                print(f"Updated imports in {file_path}")


def update_readme(
    readme_path: Path,
    project_name: str,
    description: str,
    package_name: str,
    install_env: str,
    conda_env: str,
    python_version: str,
    dry_run: bool,
) -> None:
    """
    Updates README.md content.

    Args:
        readme_path: Path to README.md.
        project_name: The project name.
        description: The project description.
        package_name: The package name.
        install_env: The installation environment used.
        conda_env: The name of the conda environment to use
        python_version: The Python version used.
        dry_run: If True, prints changes without writing to file.
    """
    if not readme_path.exists():
        return

    content = readme_path.read_text(encoding="utf-8")

    # Replace Title and Description
    content = re.sub(
        pattern=f"# {re.escape(PLACEHOLDER_README_PROJECT_NAME)}", repl=f"# {project_name}", string=content
    )
    content = re.sub(pattern=re.escape(PLACEHOLDER_DESCRIPTION_README), repl=description, string=content)

    # Remove Template Initialization Section
    # We look for the section start and end
    start_marker = "## 🚀 Template Initialization"
    end_marker = "## 🐍 Python Version"

    start_idx = content.find(start_marker)
    end_idx = content.find(end_marker)

    if start_idx != -1 and end_idx != -1:
        # Keep the end marker section
        content = content[:start_idx] + content[end_idx:]

    # Update package name in README (src/core)
    content = re.sub(
        pattern=f"src/{PLACEHOLDER_PACKAGE_NAME}",
        repl=f"src/{package_name}",
        string=content,
    )

    # Update Python Version section text
    content = re.sub(
        pattern=f"Python {re.escape(PLACEHOLDER_PYTHON_VERSION)}",
        repl=f"Python {python_version}",
        string=content,
    )
    content = re.sub(
        pattern=f"poetry python install {re.escape(PLACEHOLDER_PYTHON_VERSION)}",
        repl=f"poetry python install {python_version}",
        string=content,
    )
    content = re.sub(
        pattern=f"poetry env use {re.escape(PLACEHOLDER_PYTHON_VERSION)}",
        repl=f"poetry env use {python_version}",
        string=content,
    )

    if install_env == "conda":
        content = re.sub(
            pattern=f"mamba activate {PLACEHOLDER_CONDA_ENV}",
            repl=f"mamba activate {conda_env}",
            string=content,
        )

    if dry_run:
        print(f"[Dry Run] Would update {readme_path}")
    else:
        readme_path.write_text(data=content, encoding="utf-8")
        print(f"Updated {readme_path}")


def update_environment_yml(
    environment_yml_path: Path, package_name: str, conda_env: str, python_version: str, dry_run: bool
) -> None:
    """
    Updates README.md content.

    Args:
        environment_yml_path: Path to README.md.
        package_name: The package name.
        conda_env: The name of the conda environment to use
        python_version: The Python version used.
        dry_run: If True, prints changes without writing to file.
    """
    if not environment_yml_path.exists():
        return

    if not conda_env:
        conda_env = f"{package_name}"

    content = environment_yml_path.read_text(encoding="utf-8")

    # Replace environment name
    content = re.sub(pattern=f"name: {PLACEHOLDER_CONDA_ENV}", repl=f"name: {conda_env}", string=content)

    # Update Python Version
    content = re.sub(
        pattern=f"python={re.escape(PLACEHOLDER_PYTHON_VERSION)}",
        repl=f"python={python_version}",
        string=content,
    )

    if dry_run:
        print(f"[Dry Run] Would update {environment_yml_path}")
    else:
        environment_yml_path.write_text(data=content, encoding="utf-8")
        print(f"Updated {environment_yml_path}")


def update_self(script_path: Path, replacements: Dict[str, str], dry_run: bool) -> None:
    """Updates the script's own constants to match the new project state."""
    if not script_path.exists():
        return

    content = script_path.read_text(encoding="utf-8")

    for key, value in replacements.items():
        # Look for KEY = "..." or KEY = '...'
        # We use json.dumps to generate a safe string representation (e.g. "value")
        # and replace the existing assignment.
        # We assume the constants are defined at the top level.

        # Regex explanation:
        # ^: Start of line
        # {key}: The constant name
        # \s*=\s*: Assignment operator with optional whitespace
        # .*$: Match the rest of the line (the value)

        new_line = f"{key} = {json.dumps(value)}"
        content = re.sub(pattern=rf"^{key}\s*=\s*.*$", repl=new_line, string=content, flags=re.MULTILINE)

    if dry_run:
        print(f"[Dry Run] Would update {script_path} constants.")
    else:
        script_path.write_text(data=content, encoding="utf-8")
        print(f"Updated {script_path} constants for future runs.")


def self_update_for_next_run_of_script(
    args: Namespace,
    author: str | Any,
    description: str | Any,
    email: str | Any,
    package_name: str | Any,
    project_name: str | Any,
    python_version: str | Any,
    conda_environment: str | Any,
):
    self_replacements = {
        "PLACEHOLDER_PACKAGE_NAME": package_name,
        "PLACEHOLDER_IMPORT_NAME": package_name,
        "PLACEHOLDER_PROJECT_NAME": project_name,
        "PLACEHOLDER_README_PROJECT_NAME": project_name,
        "PLACEHOLDER_DESCRIPTION_TOML": description,
        "PLACEHOLDER_PYTHON_VERSION": python_version,
        "DEFAULT_PYTHON_VERSION": python_version,
        "PLACEHOLDER_AUTHOR": author,
        "PLACEHOLDER_EMAIL": email,
        "PLACEHOLDER_CONDA_ENV": conda_environment,
    }

    update_self(script_path=Path(__file__), replacements=self_replacements, dry_run=args.dry_run)


def gather_build_and_env_fields(args: Namespace, package_name: str | Any) -> tuple[Any, Any]:
    install_env = args.install_env
    if not install_env:
        install_env = prompt_user(prompt="Install Environment", default=DEFAULT_INSTALL_ENV, choices=VALID_INSTALL_ENVS)

    conda_env_name = None
    if install_env == "conda":
        conda_env_name = args.conda_env_name or prompt_user(prompt="Conda Environment Name", default=f"{package_name}")
    return conda_env_name, install_env


def gather_metadata_fields(args: Namespace) -> tuple[str | Any, str | Any, str | Any, str | Any, str | Any, str | Any]:
    project_name = args.project_name or prompt_user(prompt="Project Name", default=PLACEHOLDER_PROJECT_NAME)
    package_name_args = [
        "Package Name (snake_case)",
        PLACEHOLDER_IMPORT_NAME.lower().replace(" ", "_").replace("-", "_"),
    ]
    if project_name != PLACEHOLDER_PROJECT_NAME:
        package_name_args = ["Package Name (snake_case)", project_name.lower().replace(" ", "_").replace("-", "_")]
    package_name = args.package_name or prompt_user(prompt=package_name_args[0], default=package_name_args[1])
    description = args.description or prompt_user(prompt="Project Description", default=PLACEHOLDER_DESCRIPTION_TOML)
    author = args.author or prompt_user(prompt="Author Name", default=PLACEHOLDER_AUTHOR)
    email = args.email or prompt_user(prompt="Author Email", default=PLACEHOLDER_EMAIL)
    python_version = args.python_version or prompt_user(
        prompt="Python Version", default=DEFAULT_PYTHON_VERSION, choices=VALID_PYTHON_VERSIONS
    )
    return author, description, email, package_name, project_name, python_version


def generate_args_and_parser() -> Namespace:
    parser = argparse.ArgumentParser(description="Initialize the project from the template.")

    # Project Metadata
    parser.add_argument("--project-name", help="Name of the project")
    parser.add_argument("--package-name", help="Python package name (snake_case)")
    parser.add_argument("--description", help="Brief project description")
    parser.add_argument("--author", help="Author's name")
    parser.add_argument("--email", help="Author's email")

    # Technical Configuration
    parser.add_argument("--python-version", choices=VALID_PYTHON_VERSIONS, help="Target Python version")
    parser.add_argument("--install-env", choices=VALID_INSTALL_ENVS, help="Tool for virtual environment management")

    # Conda Specifics
    parser.add_argument("--conda-env-name", help="Name of the conda environment")

    # Flags
    parser.add_argument("--dry-run", action="store_true", help="Preview changes without writing to disk")

    args = parser.parse_args()
    return args


# --- Main Execution ---


def main() -> None:
    """
    Main execution function for the initialization script.

    Parses arguments, gathers user input, and triggers file updates.
    """
    args = generate_args_and_parser()

    if INIT_MARKER_FILE.exists() and not args.dry_run:
        print("\n⚠️  WARNING: It looks like this project has already been initialized.")
        print(f"Marker file exists: {INIT_MARKER_FILE}")
        print("Re-running this script might overwrite your changes or cause unexpected behavior.")

        should_continue = prompt_user(prompt="Do you want to continue anyway?", default="no", choices=["yes", "no"])
        if should_continue != "yes":
            print("Aborting initialization.")
            return

    print("🚀 Starting Project Initialization...")

    # 1. Gather Inputs
    author, description, email, package_name, project_name, python_version = gather_metadata_fields(args=args)

    conda_env_name, install_env = gather_build_and_env_fields(args=args, package_name=package_name)

    # 3. Execution
    print("\nApplying changes...")

    # Update pyproject.toml
    update_pyproject_toml(
        filepath=PYPROJECT_TOML,
        package_name=package_name,
        description=description,
        author=author,
        email=email,
        python_version=python_version,
        dry_run=args.dry_run,
    )

    # Rename Directory and Update Imports
    if package_name != PLACEHOLDER_PACKAGE_NAME:
        rename_package_directory(package_name=package_name, dry_run=args.dry_run)

    # Update README.md
    update_readme(
        readme_path=README_MD,
        project_name=project_name,
        description=description,
        package_name=package_name,
        install_env=install_env,
        conda_env=conda_env_name,
        python_version=python_version,
        dry_run=args.dry_run,
    )

    # Update environment.yml
    update_environment_yml(
        environment_yml_path=ENVIRONMENT_YML,
        package_name=package_name,
        conda_env=conda_env_name,
        python_version=python_version,
        dry_run=args.dry_run,
    )

    # 4. Update self (the script itself) to prepare for next run
    self_update_for_next_run_of_script(
        args=args,
        author=author,
        description=description,
        email=email,
        package_name=package_name,
        project_name=project_name,
        python_version=python_version,
        conda_environment=conda_env_name,
    )

    print("\n✅ Initialization Complete!")
    if args.dry_run:
        print("(This was a dry run. No files were modified.)")
    else:
        INIT_MARKER_FILE.touch()
        print("\n🔍  Please review the changes and commit them.")
        print("\n📦  You can now process to installing the package using the 'make install' command.")


if __name__ == "__main__":
    main()
