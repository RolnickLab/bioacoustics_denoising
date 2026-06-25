# Bioacoustics spectral gating 

This repository contains code for our spectral gating method that removes small components in the spectral domain before reconstructing the signal. It also contains code for competing methods and evaluating on the NOIZEUS birdsong dataset

## 🐍 Python Version

This project uses **Python 3.10**.

The [Quick Start](#-quick-start) section provides a few ways of managing your python version for this project.

## 📦 Package & Environment Management

- **Dependency Management:** We use **[Poetry](https://python-poetry.org/docs/)** for managing Python dependencies.
  - Dependencies are defined in `pyproject.toml`.
  - `poetry.lock` locks specific package versions for reproducible builds.
- **Environment Management:** You can use **Poetry** (recommended) or **Conda/Mamba**.
  > **Important:** If using Conda/Mamba, use it *only* to manage the Python version and non-Python binaries. **Always** use `poetry` to manage the Python packages (with `poetry install`, `poetry add`, etc.).

## ⚡ Quick Start

Follow one of these two methods to set up your environment and install dependencies.

### Recommended: Poetry-Managed Environment

This method uses Poetry to create and manage a virtual environment directly within the project folder.

1. **Configure Poetry:** (One-time command)

   ```bash
   # Configures Poetry to create a .venv folder in the project directory
   poetry config virtualenvs.in-project true --local
   ```

2. **Create Environment & Install:**

   ```bash
   # If Python 3.11 is not available on your system
   # Experimental (Requires poetry >= 2.1.1)
   poetry python install 3.10

   # Install all dependencies from pyproject.toml
   poetry install

   # Need to install pysepm for metrics 
   source $(poetry env info --path)/bin/activate
   pip3 install https://github.com/schmiph2/pysepm/archive/master.zip
   ```

3. **Activate Environment:**

   ```bash
   # This works inside a bash script
   source $(poetry env info --path)/bin/activate

   # (Optional) Alternatively, prefix commands with `poetry run`
   # Example: poetry run python my_script.py
   ```

4. **Install Pre-Commit Hooks:**

   ```bash
   # Set up git hooks for automatic code linting/formatting
   pre-commit install
   ```

### Alternative: Conda/Mamba-Managed Environment

This method is common if you already use `conda` or `mamba` as your primary environment manager.

1. **Create Environment:**

   - *First, edit `environment.yml` to set your desired environment name.*

   ```bash
   # We recommend mamba, but conda works too
   mamba env create -f environment.yml
   ```

2. **Activate Environment:**

   ```bash
   mamba activate core
   ```

3. **Install Dependencies with Poetry:**

   - Even inside a Conda environment, we use Poetry to manage Python packages.

   ```bash
   # This will install dependencies from pyproject.toml into the active conda env
   poetry install
   ```

4. **Install Pre-Commit Hooks:**

   ```bash
   # Set up git hooks for automatic code linting/formatting
   pre-commit install
   ```

## 📖 Project Usage

How to install / run scripts

## 🌐 Environment & Portability Note

This template is designed for reproducibility using the `poetry.lock` file.

## 🛠️ Development Workflow

### Adding Dependencies

To add new dependencies, see the [Contributing guidelines](CONTRIBUTING.md#adding-dependencies).

### Pre-commit

This project uses `pre-commit` for automated code formatting and linting. The hooks are defined in `.pre-commit-config.yaml`.

- **Installation:** The `pre-commit install` command (in the [Quick Start](#-quick-start)) installs git hooks that run automatically before each commit.
- **Automatic Fixes:** When you `git commit`, `pre-commit` will run. It will automatically fix many formatting issues (like `black`). If it makes changes, your commit will be aborted. Simply `git add .` the changes and commit again.
- **Manual Run:** You can run all checks on all files manually at any time:
  ```bash
  pre-commit run --all-files
  ```
- **Uninstalling:** To remove the git hooks:
  ```bash
  pre-commit uninstall
  ```

### Contributing

Please read and follow the [Contributing guidelines](CONTRIBUTING.md) for details on submitting code, running tests, and managing dependencies.
