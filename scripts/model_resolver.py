import json
import os

def load_model_resolve_map():
    base = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    path = os.path.join(base, "models", "resolve_map.json")
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

_MAP = load_model_resolve_map()

def resolve_model_name(name: str) -> str:
    return _MAP.get(name, name)
