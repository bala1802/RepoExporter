# RepoExporter

RepoExporter is a small utility that exports a GitHub repository's directory tree and source code into local text files using the GitHub REST API.

It is designed for quickly inspecting or indexing a repository's structure and contents without cloning it locally.

---

## Features

- Fetches the latest commit tree for a given branch of a GitHub repository via the GitHub API.
- Generates a human‑readable directory tree and saves it to `structure.txt`.
- Downloads the contents of all non‑ignored files and concatenates them into `all_code.txt` with per‑file headers.
- Skips common non‑code and environment files (e.g., `.git/`, virtualenvs, lock files, config files).
- Uses a personal access token from the `GITHUB_TOKEN` environment variable for authenticated API access.

---

## How it works

The core logic lives in `code_extraction.py` and runs as a script that performs four main steps when executed.

At a high level, it discovers the current tree for the configured branch, filters and renders the structure, then fetches and decodes each file's content.

### 1. Configuration and authentication

- Reads `GITHUB_TOKEN` from environment variables and builds `HEADERS` with `Authorization: token <TOKEN>` and the GitHub v3 media type.
- Hard‑codes the repository coordinates:
  - `OWNER = "bala1802"`
  - `REPO = "VertexAIAgentEngine_CICD_Pipeline_Demo"`
  - `BRANCH = "main"`.
- URL‑encodes the branch name for safe use in API URLs using `urllib.parse.quote`.

You must ensure `GITHUB_TOKEN` is set to a valid GitHub personal access token with `repo` read access before running the script.

### 2. Fetch branch and tree

- Calls `GET /repos/{owner}/{repo}/branches/{branch}` to retrieve branch metadata and extract the latest commit SHA.
- Calls `GET /repos/{owner}/{repo}/git/trees/{sha}?recursive=1` to fetch the full recursive tree for that commit.
- Validates response status codes, raising an exception with response text if either call fails.

The tree payload is stored as a list of objects from the `"tree"` field of the GitHub response.

### 3. Build and export directory tree

To construct a textual tree:

- A `SKIP` tuple defines paths and filenames to ignore, including:
  - `".git/"`, `".venv/"`, `"logs/"`, `"pyenv/"`, `".DS_Store"`, `".gitignore"`, `"README.md"`, `"LICENSE"`, `"uv.lock"`, `"pyproject.toml"`, `"pytest.ini"`, `"requirements.txt"`.
- `should_skip(path: str) -> bool` returns `True` if the path starts with any of those prefixes.
- `make_tree()`:
  - Iterates over all tree entries.
  - Skips items where `should_skip(path)` is `True`.
  - Splits each path on `/` and builds a nested dictionary structure representing directories and files.
- `render_tree(node, prefix="")`:
  - Recursively walks the nested dictionary.
  - Produces a list of strings with connectors `├──`, `└──` and vertical guides `│` to mimic a typical tree output.

The script prints a status line, then writes the joined tree lines to `structure.txt` in UTF‑8 encoding.

Example snippet from `structure.txt` (illustrative):

```text
├── src
│ ├── main.py
│ └── utils
│   └── helpers.py
└── tests
  └── test_main.py
```

---

## 4. Export all file contents

After generating the tree, the script extracts file contents:

- Prints a status message indicating code extraction has started.
- Opens `all_code.txt` for writing in UTF‑8 encoding.
- Iterates over all items in the Git tree:
  - Skips items where `should_skip(path)` is `True`.
  - Processes only items with `"type" == "blob"` (i.e., files).
- For each blob:
  - Uses the `url` field from the tree entry to call `GET /repos/{owner}/{repo}/git/blobs/{sha}` via the GitHub API.
  - Reads the `"content"` field, which is Base64‑encoded, and decodes it into a UTF‑8 string, ignoring decoding errors if present.
  - Writes a header and the decoded content to `all_code.txt`:

    ```text
    ===== FILE: path/to/file.py =====
    <file contents here>
    ```

- Prints a final status message when all file contents have been written.

This produces a single consolidated text file suitable for indexing, search, or feeding into downstream tools like LLMs.

---

## Installation

The project is defined as a Python package with minimal dependencies via `pyproject.toml`.

### Requirements

- Python 3.10 or later (`requires-python = ">=3.10"`).
- `requests` library (declared as a dependency).
- A GitHub personal access token available in the `GITHUB_TOKEN` environment variable.

### Setup

Using `pip` from the project root (assuming you have `pip` configured for your environment):

```bash
pip install .
```

This will install the `repoexporter` package and its dependency `requests` into your environment.

Alternatively, you can simply install dependencies and run the script directly:

```bash
pip install requests
```

---

## Usage

The package currently exposes a minimal `main.py` entry point and a script file `code_extraction.py`.

The `main.py` file is a placeholder that prints `"Hello from repoexporter!"` when executed as a script.

### 1. Set environment variables

Before running the extraction, export your GitHub token:

```bash
export GITHUB_TOKEN="ghp_your_personal_access_token"
```

On Windows PowerShell:

```powershell
$env:GITHUB_TOKEN = "ghp_your_personal_access_token"
```

### 2. Run the extractor

From the repository root, run:

```bash
python code_extraction.py
```

This will:

- Fetch the tree for `VertexAIAgentEngine_CICD_Pipeline_Demo` on the `main` branch.
- Generate `structure.txt` with the filtered directory tree.
- Generate `all_code.txt` with concatenated contents of all non‑ignored files.

If you installed via `pip install .`, you can also run the package entry script directly:

```bash
python -m repoexporter
```

Note: As currently implemented, `python -m repoexporter` only calls `main()` which prints a basic greeting; the extraction logic runs when `code_extraction.py` is executed directly.

---

## Customization

You can adapt RepoExporter to match different repositories and filtering needs by editing `code_extraction.py`.

Common customization points:

- **Repository coordinates**: Change `OWNER`, `REPO`, and `BRANCH` to target a different GitHub repository and branch.
- **Skip list**: Modify the `SKIP` tuple or the `should_skip` function if you want to include or exclude additional paths, file types, or config files.
- **Output paths**: Update the filenames `structure.txt` and `all_code.txt` or write to a different directory as required.
- **Error handling and logging**: Extend the basic exception handling with retries, logging frameworks, or rate‑limit handling as needed.

---

## Project structure

At a glance, the repository contains the following files:

```text
RepoExporter/
├── .gitignore
├── .python-version
├── LICENSE
├── README.md
├── code_extraction.py
├── main.py
└── pyproject.toml
```

- `code_extraction.py`: Main script that talks to the GitHub API, builds the tree, and writes `structure.txt` and `all_code.txt`.
- `main.py`: Simple entry point stub that prints a greeting when run as `python -m repoexporter` or `python main.py`.
- `pyproject.toml`: Project metadata, including name, version, Python requirement, and dependencies.
- `LICENSE`: Apache‑2.0 license file.
- `README.md`: Project README (this document).

---

## License

This project is licensed under the Apache License 2.0, as specified in the `LICENSE` file in the repository root.
