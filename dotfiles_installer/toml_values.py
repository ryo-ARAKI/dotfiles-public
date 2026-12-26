"""TOML values shared by Starship and Codex. Callers choose table layout."""
import json

try:
    import tomllib
except ModuleNotFoundError:  # Unrelated installer paths work without Python 3.11.
    tomllib = None


def quote(text: str) -> str:
    return json.dumps(text, ensure_ascii=False).replace("\x7f", "\\u007f")


def toml_value(value) -> str:
    if isinstance(value, str):
        return quote(value)
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, list):
        return "[" + ", ".join(toml_value(item) for item in value) + "]"
    if isinstance(value, dict):
        return "{ " + ", ".join(f"{quote(k)} = {toml_value(v)}" for k, v in value.items()) + " }"
    raise ValueError("Unsupported TOML setting type")
