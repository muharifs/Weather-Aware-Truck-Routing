"""Static import checks that keep the separation rules from eroding (no code is executed)."""
import ast
from pathlib import Path

ROUTING_DIR = Path(__file__).resolve().parents[1]

# Anything that can reach the network, directly or through our own client modules.
NETWORK_MODULES = ('httpx', 'requests', 'urllib', 'socket', 'django.core.cache',
                   'http', 'geocoding', 'routing', 'weather', 'planner')


def imported_names(relative_path: str) -> set[str]:
    """Every module or object imported by a file in the routing app, without leading dots."""
    tree = ast.parse((ROUTING_DIR / relative_path).read_text(encoding='utf-8'))
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ''
            if module:
                names.add(module)
            names.update(f'{module}.{alias.name}' if module else alias.name for alias in node.names)
    return names


def _matches(name: str, banned: str) -> bool:
    parts = name.split('.')
    if '.' in banned:
        return name == banned or name.startswith(banned + '.')
    return banned in parts


def assert_no_imports(relative_path: str, banned: tuple[str, ...]):
    offending = sorted(n for n in imported_names(relative_path) if any(_matches(n, b) for b in banned))
    assert not offending, f'{relative_path} must not import {offending}'


def assert_no_network_imports(relative_path: str):
    assert_no_imports(relative_path, NETWORK_MODULES)
