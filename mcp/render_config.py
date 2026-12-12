#!/usr/bin/env python3
"""Print the portable MCP config with absolute paths. Never edit live config."""
import argparse
import json
from pathlib import Path, PureWindowsPath


def render(home):
    if PureWindowsPath(home).is_absolute():
        home = PureWindowsPath(home).as_posix().rstrip("/")
        python = "Scripts/python.exe"
    else:
        path = Path(home).expanduser()
        if not path.is_absolute():
            raise ValueError("--home must be an absolute path")
        home = path.as_posix().rstrip("/")
        python = "bin/python"
    template = Path(__file__).with_name("opencode.example.json").read_text()
    config = json.loads(template)

    def replace(value):
        if isinstance(value, str):
            return value.replace("<ABS_HOME>", home).replace(".venv/bin/python", ".venv/" + python)
        if isinstance(value, list):
            return [replace(item) for item in value]
        if isinstance(value, dict):
            return {key: replace(item) for key, item in value.items()}
        return value

    return replace(config)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home", default=str(Path.home()))
    args = parser.parse_args()
    try:
        print(json.dumps(render(args.home), indent=2))
    except ValueError as error:
        parser.error(str(error))
