# Bioacoustics spectral gating 

This repository contains code for our spectral gating method that removes small components in the spectral domain before reconstructing the signal. It also contains code for competing methods and evaluating on the NOIZEUS birdsong dataset


### 3. 📦 Configure the Project

#### 🤖 Automated Configuration and Customization

**New!!! - Automated configuration is now available - For new projects only**

> ***!!!** - Make sure all in progress modifications are either commited or stashed.*
>
> ***!!!** - Make you've read this section and get to know the structure and tools, as
> it will also take care of the cleanup after initialization.*
>
> ***!!!** - Script has been tested and generally works again after the first
> initialization (Say, you want to change the package name or update the python
> version).
> However, unforeseen issues may occur in more advanced repositories.*

- To try out the initialization without file modification:
  ```bash
  python scripts/auto_project_init_script.py --dry-run
  ```
- To initialize the project:
  ```bash
  python scripts/auto_project_init_script.py
  ```

#### ⚙️ Project Configurations

**Define the important metadata**

| File / Location  | Variable / Item                            | Action                                                                                                                                                                                             |
| :--------------- | :----------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `pyproject.toml` | `description` (Line #4)                    | **RepUpdatelace** with your project description.                                                                                                                                                   |
| `pyproject.toml` | `authors` (Line #5)                        | **Replace** with your name.                                                                                                                                                                        |
| `pyproject.toml` | **(Optional)** `python =` (Line #6)        | **Update** `"python ="` if you plan on using a different version. Also update the [Python version](#-python-version) section, as well as the `PYTHON_VERSION` variable if this is the case.        |

#### 📦 Customizing the project

\**Setting a custom package name (Optional)*

**Goal:** Rename the default `src/specprune` folder to your specific package name (e.g., `my_package`) to enable `from my_package import ...`.

> **Note:** Your package name must use **`snake_case`** (lowercase with underscores).
>
> - ❌ Bad: `my-package`, `MyPackage`
> - ✅ Good: `my_package`

| File / Location  | Variable / Item   | Action                                           |
| :--------------- | :---------------- | :----------------------------------------------- |
| **Project Root** | `src/specprune` folder | **Rename** this folder to your new package name. |
| `pyproject.toml` | `name` (Line #2)  | **Replace** `"core"` with your new package name. |

**Review Tooling:**

- Read the `## 📦 Package & Environment Management` section below.
- Pay special attention to the note on `poetry.lock` if you work across multiple clusters (e.g., DRAC and Mila).
- The first time you run `poetry install`, it will create the `poetry.lock` file, locking your dependency versions.

**Working Across Different Clusters (e.g., DRAC, Mila):**

You may encounter dependency issues if you generate the `poetry.lock` file on one machine (e.g., Mila, with newer libraries) and then try to `poetry instlal` on another (e.g., DRAC, which often has older system libraries).

**Recommendation:**

- **If you work on DRAC:** It is usually recommended to **first** set up your environment on DRAC, especially if you plan on using DRAC's pre-built python wheels. This ensures you are using library versions compatible with the cluster's older environment, which will also work on newer systems like Mila or your local machine.
- **If you encounter persistent issues:** As a last resort, you can add `poetry.lock` to your `.gitignore` file. This is generally discouraged as it reduces reproducibility. If you do this, you must be very careful to manage your dependencies in `pyproject.toml` with explicit version ranges (e.g., `pandas>=1.2.3,<1.3.0`).

### 4. Final Cleanup

1. **Delete This Section:** Remove this entire `## ⚠️ ATTENTION` section from your new `README.md`.
2. **Update the README:** Change the title and description at the top of this file.
3. **Add Instructions:** Fill out the `## 📖 Project Usage` section with instructions for *your* project.
4. **Commit:** Commit your changes.

______________________________________________________________________

## 🐍 Python Version

This project uses **Python 3.11**.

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
   poetry python install 3.11

   # Create the environment using Python 3.11
   poetry env use 3.11

   # Install all dependencies from pyproject.toml
   poetry install
   ```

3. **Activate Environment:**

   ```bash
   source .venv/bin/activate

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

\<INSERT_YOUR_INSTRUCTIONS_HERE>

(e.g., How to run your main scripts, what the package does, basic examples)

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
