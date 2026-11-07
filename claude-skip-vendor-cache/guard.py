import json
import sys

IGNORED_SEGMENTS = {
    ".git", ".svn", ".hg", ".bzr", ".DS_Store", "Thumbs.db",
    "vendor", "vendors", "third_party", "third-party", "thirdparty", "3rdparty",
    "deps", "external", "externals", "packages",
    ".cache", "cache", ".tmp", "tmp", "temp", ".temp",
    "dist", "build", "out", "output", "bin", "obj", "coverage", ".nyc_output", "htmlcov",
    "node_modules", "bower_components", "jspm_packages", ".npm", ".yarn", ".pnpm-store",
    ".next", ".nuxt", ".svelte-kit", ".astro", ".remix", ".vercel", ".netlify",
    ".turbo", ".parcel-cache", ".vite", ".rollup.cache", ".webpack", ".eslintcache", ".stylelintcache", ".angular", "storybook-static",
    "__pycache__", ".venv", "venv", "env", ".env", "virtualenv", ".virtualenv",
    ".pytest_cache", ".mypy_cache", ".ruff_cache", ".tox", ".nox", ".hypothesis",
    ".pytype", ".pyre", ".ipynb_checkpoints", ".eggs", "site-packages", "__pypackages__",
    "storage", ".gradle", ".m2", ".ivy2", ".sbt", ".bsp", ".metals", ".bloop",
    "target", ".cargo", ".gocache",
    "cmake-build-debug", "cmake-build-release", "cmake-build-relwithdebinfo", "cmake-build-minsizerel",
    "CMakeFiles", ".ccls-cache", ".clangd", "bazel-bin", "bazel-out", "bazel-testlogs",
    ".nuget", "TestResults", ".bundle",
    ".dart_tool", ".pub-cache", ".pub", "Pods", "DerivedData", ".swiftpm", "Carthage",
    "_build", ".elixir_ls", ".stack-work", "dist-newstyle",
    ".terraform", ".terragrunt-cache",
    ".idea", ".vscode", ".vs", ".fleet", ".eclipse", ".settings",
}

def has_ignored_segment(text: str) -> str | None:
    if not text:
        return None
    normalized = text.replace("\\", "/")
    parts = [p for p in normalized.split("/") if p and p != "."]
    for part in parts:
        if part in IGNORED_SEGMENTS or part.endswith(".egg-info") or part.endswith(".dist-info"):
            return part
    return None

def has_exclusions(tool_input: dict) -> bool:
    glob_val = str(tool_input.get("glob") or "")
    pattern_val = str(tool_input.get("pattern") or "")
    combined = f"{glob_val} {pattern_val}"
    return ("!" in combined) and any(
        d in combined
        for d in ("node_modules", "vendor", "third_party", ".venv", "__pycache__", ".git", ".cache", "target", "dist", "build")
    )

def main():
    try:
        payload = json.load(sys.stdin)
    except Exception:
        sys.exit(0)

    if payload.get("tool_name") not in ("Glob", "Grep", "Search"):
        sys.exit(0)

    tool_input = payload.get("tool_input") or {}
    target_path = tool_input.get("path") or ""
    pattern = tool_input.get("pattern") or ""

    matched = has_ignored_segment(target_path) or has_ignored_segment(pattern)
    if matched:
        print(
            f"[claude-skip-vendor-cache] Blocked search inside '{matched}': skip vendor, third-party, virtual environment, build, and cache directories.",
            file=sys.stderr,
        )
        sys.exit(2)

    if pattern in ("**/*", "**", "*") and not target_path and not has_exclusions(tool_input):
        print(
            "[claude-skip-vendor-cache] Blocked unfiltered root search ('**/*'): scope `path` to source folders or pass negative globs (`!**/.venv/**`, `!**/node_modules/**`, `!**/vendor/**`, `!**/third_party/**`, `!**/__pycache__/**`).",
            file=sys.stderr,
        )
        sys.exit(2)

    sys.exit(0)

if __name__ == "__main__":
    main()
