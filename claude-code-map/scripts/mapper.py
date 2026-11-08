#!/usr/bin/env python3
"""Token-lean, zero-dependency codebase AST & symbol mapper."""
from __future__ import annotations

import argparse
import ast
import os
import re
import sys
from pathlib import Path

IGNORE_DIRS = {
    ".git", ".hg", ".svn", "node_modules", ".venv", "venv", "env",
    "__pycache__", ".mypy_cache", ".pytest_cache", ".ruff_cache",
    "dist", "build", ".next", ".nuxt", "target", "out", "coverage",
    ".idea", ".vscode", "vendor",
}

SUPPORTED_EXTS = {
    ".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs",
    ".go", ".rs", ".java", ".kt", ".cpp", ".cc", ".c", ".h", ".hpp",
    ".cs", ".rb", ".php", ".swift",
}

REGEX_PATTERNS = {
    "js_ts": re.compile(
        r"^\s*(?:export\s+)?(?:default\s+)?(?:declare\s+)?(?:abstract\s+)?"
        r"(?:async\s+)?(?:function\*?|class|interface|type|enum)\s+([A-Za-z0-9_$]+)"
    ),
    "js_arrow": re.compile(
        r"^\s*(?:export\s+)?(?:const|let|var)\s+([A-Za-z0-9_$]+)\s*=\s*(?:async\s*)?\([^)]*\)\s*(?::[^=]+)?=>"
    ),
    "go": re.compile(r"^\s*(?:func\s+(?:\([^)]+\)\s+)?|type\s+)([A-Za-z0-9_]+)"),
    "rust": re.compile(r"^\s*(?:pub(?:\([^)]+\))?\s+)?(?:async\s+)?(?:fn|struct|enum|trait|impl|mod|type)\s+([A-Za-z0-9_<>]+)"),
    "c_java": re.compile(
        r"^\s*(?:public|private|protected|internal|static|final|abstract|virtual|override|async|\s)*"
        r"(?:class|interface|enum|struct|record|trait|protocol)\s+([A-Za-z0-9_]+)"
    ),
}

IMPORT_REGEX = re.compile(r"^\s*(?:import\s+.+|from\s+['\"\.].+|use\s+.+;|#include\s+.+)$")


def _end_line(node: ast.AST) -> str:
    end = getattr(node, "end_lineno", None)
    return f"-{end}" if end and end != node.lineno else ""


def _first_doc(node: ast.AST) -> str:
    doc = ast.get_docstring(node, clean=True)
    if not doc:
        return ""
    first = doc.splitlines()[0].strip()
    return f"  # {first[:60]}" if first else ""


def map_python(path: Path, show_imports: bool = False) -> list[str]:
    try:
        source = path.read_text(encoding="utf-8", errors="ignore")
        tree = ast.parse(source)
    except SyntaxError:
        return ["  [SyntaxError parsing file]"]

    lines: list[str] = []
    mod_doc = _first_doc(tree)
    if mod_doc:
        lines.append(f'  """{mod_doc.lstrip(" #")}"""')

    if show_imports:
        imports = []
        for node in tree.body:
            if isinstance(node, ast.Import):
                imports.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                prefix = "." * node.level
                imports.append(f"{prefix}{node.module}")
        if imports:
            lines.append(f"  imports: {', '.join(imports[:15])}{' ...' if len(imports) > 15 else ''}")

    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            bases = [ast.unparse(b) for b in node.bases]
            base_str = f"({', '.join(bases)})" if bases else ""
            lines.append(f"  class {node.name}{base_str}:  # L{node.lineno}{_end_line(node)}{_first_doc(node)}")
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    prefix = "async def" if isinstance(item, ast.AsyncFunctionDef) else "def"
                    args = ast.unparse(item.args)
                    ret = f" -> {ast.unparse(item.returns)}" if item.returns else ""
                    lines.append(f"    {prefix} {item.name}({args}){ret}  # L{item.lineno}{_end_line(item)}")
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            prefix = "async def" if isinstance(node, ast.AsyncFunctionDef) else "def"
            args = ast.unparse(node.args)
            ret = f" -> {ast.unparse(node.returns)}" if node.returns else ""
            lines.append(f"  {prefix} {node.name}({args}){ret}  # L{node.lineno}{_end_line(node)}{_first_doc(node)}")
    return lines


def map_regex(path: Path, show_imports: bool = False) -> list[str]:
    ext = path.suffix.lower()
    lines: list[str] = []
    imports: list[str] = []

    for idx, raw_line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
        stripped = raw_line.strip()
        if not stripped or stripped.startswith(("//", "/*", "*", "#!")):
            continue

        if show_imports and IMPORT_REGEX.match(raw_line):
            imports.append(stripped[:60])
            continue

        matched = False
        if ext in {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"}:
            if REGEX_PATTERNS["js_ts"].match(raw_line) or REGEX_PATTERNS["js_arrow"].match(raw_line):
                matched = True
        elif ext == ".go":
            if REGEX_PATTERNS["go"].match(raw_line):
                matched = True
        elif ext == ".rs":
            if REGEX_PATTERNS["rust"].match(raw_line):
                matched = True
        else:
            if REGEX_PATTERNS["c_java"].match(raw_line):
                matched = True

        if matched:
            clean = re.sub(r"\s*\{\s*$", "", stripped)[:95]
            lines.append(f"  {clean}  # L{idx}")

    if show_imports and imports:
        lines.insert(0, f"  imports: {' | '.join(imports[:8])}{' ...' if len(imports) > 8 else ''}")
    return lines


def iter_files(root: Path):
    if root.is_file():
        yield root
        return
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORE_DIRS and not d.startswith("."))
        for fname in sorted(filenames):
            p = Path(dirpath) / fname
            if p.suffix.lower() in SUPPORTED_EXTS:
                yield p


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", nargs="?", default=".", help="Directory or file to scan")
    parser.add_argument("--grep", help="Filter output to symbols/files matching substring (case-insensitive)")
    parser.add_argument("--imports", action="store_true", help="Include top-level imports per file")
    parser.add_argument("--tree", action="store_true", help="List supported source files with line counts only")
    parser.add_argument("--max-lines", type=int, default=300, help="Maximum output lines before truncating (default: 300)")
    args = parser.parse_args()

    root = Path(args.target)
    if not root.exists():
        sys.exit(f"error: path not found: {root}")

    grep_lower = args.grep.lower() if args.grep else None
    emitted_lines = 0
    files_shown = 0
    files_skipped = 0

    for f in iter_files(root):
        rel = f.as_posix()
        if args.tree:
            try:
                lc = sum(1 for _ in f.open("r", encoding="utf-8", errors="ignore"))
            except OSError:
                continue
            if grep_lower and grep_lower not in rel.lower():
                continue
            if emitted_lines >= args.max_lines:
                files_skipped += 1
                continue
            print(f"{rel} ({lc} lines)")
            emitted_lines += 1
            files_shown += 1
            continue

        out = map_python(f, args.imports) if f.suffix.lower() == ".py" else map_regex(f, args.imports)
        if not out:
            continue

        if grep_lower:
            if grep_lower not in rel.lower():
                out = [ln for ln in out if grep_lower in ln.lower()]
                if not out:
                    continue

        block_lines = 1 + len(out)
        if emitted_lines + block_lines > args.max_lines and emitted_lines > 0:
            files_skipped += 1
            continue

        print(f"\n{rel}:")
        print("\n".join(out))
        emitted_lines += block_lines
        files_shown += 1

    if files_skipped > 0:
        print(f"\n... truncated ({files_skipped} more file(s) omitted; narrow target directory, use --grep, or raise --max-lines).")
    elif files_shown == 0:
        print("No matching symbols or supported source files found.")


if __name__ == "__main__":
    main()
