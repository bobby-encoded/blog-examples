"""Fail the build if one module imports another module's private parts."""
import ast
import pathlib
import sys

ROOT = pathlib.Path("shop")
MODULES = {p.name for p in ROOT.iterdir() if p.is_dir()}


def violations():
    for path in sorted(ROOT.rglob("*.py")):
        parts = path.relative_to(ROOT).parts
        owner = parts[0] if len(parts) > 1 else None
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.ImportFrom) and node.module:
                target = node.module.split(".")  # e.g. shop.inventory._internal
                if len(target) > 2 and target[1] in MODULES and target[1] != owner:
                    yield f"{path}: imports {node.module}"


found = list(violations())
for v in found:
    print("BOUNDARY VIOLATION:", v)
sys.exit(1 if found else 0)
