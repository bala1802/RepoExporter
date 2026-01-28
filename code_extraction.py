import os
import requests
import base64
from urllib.parse import quote
from collections import defaultdict

TOKEN = os.getenv("GITHUB_TOKEN")

HEADERS = {
    "Authorization": f"token {TOKEN}",
    "Accept": "application/vnd.github+json"
}

OWNER = "bala1802"
REPO = "VertexAIAgentEngine_CICD_Pipeline_Demo"
BRANCH = "main"

encoded_branch = quote(BRANCH, safe="")

# ---------------------------
# 1. Get branch info
# ---------------------------
branch_url = f"https://api.github.com/repos/{OWNER}/{REPO}/branches/{encoded_branch}"
branch_resp = requests.get(branch_url, headers=HEADERS)

if branch_resp.status_code != 200:
    raise Exception(f"Branch API failed: {branch_resp.status_code} → {branch_resp.text}")

branch_data = branch_resp.json()
commit_sha = branch_data["commit"]["sha"]

# ---------------------------
# 2. Get repo tree
# ---------------------------
tree_url = f"https://api.github.com/repos/{OWNER}/{REPO}/git/trees/{commit_sha}?recursive=1"
tree_resp = requests.get(tree_url, headers=HEADERS)

if tree_resp.status_code != 200:
    raise Exception(f"Tree API failed: {tree_resp.status_code} → {tree_resp.text}")

tree = tree_resp.json()["tree"]

# ---------------------------
# Filters
# ---------------------------
SKIP = (
    ".git/", ".venv/", "logs/", "pyenv/",
    ".DS_Store", ".gitignore", "README.md", "LICENSE",
    "uv.lock", "pyproject.toml", "pytest.ini", "requirements.txt"
)

def should_skip(path: str) -> bool:
    return path.startswith(SKIP)

# ---------------------------
# 3. Build directory tree structure
# ---------------------------
def make_tree():
    root = {}

    for item in tree:
        path = item["path"]
        if should_skip(path):
            continue

        parts = path.split("/")
        current = root

        for part in parts:
            current = current.setdefault(part, {})

    return root

def render_tree(node, prefix=""):
    lines = []
    keys = sorted(node.keys())

    for i, name in enumerate(keys):
        is_last = i == len(keys) - 1
        connector = "└── " if is_last else "├── "
        lines.append(prefix + connector + name)

        extension = "    " if is_last else "│   "
        lines.extend(render_tree(node[name], prefix + extension))

    return lines

print("🌳 Generating repository tree...")
directory_tree = make_tree()
tree_lines = render_tree(directory_tree)

with open("structure.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(tree_lines))

print("✅ Tree saved to structure.txt")

# ---------------------------
# 4. Extract file contents (your original logic)
# ---------------------------
print("📦 Extracting file contents...")

with open("all_code.txt", "w", encoding="utf-8") as f:
    for item in tree:
        path = item["path"]

        if should_skip(path):
            continue

        if item["type"] == "blob":
            file_url = item["url"]
            file_data = requests.get(file_url, headers=HEADERS).json()

            content = base64.b64decode(
                file_data.get("content", "")
            ).decode("utf-8", errors="ignore")

            f.write(f"\n\n===== FILE: {path} =====\n")
            f.write(content)

print("✅ All files saved to all_code.txt")