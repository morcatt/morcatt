"""Builds README.md and tv.json from profile.yml.

Run from the repository root: python3 scripts/build.py
"""
import json
import pathlib

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main():
    data = yaml.safe_load((ROOT / "profile.yml").read_text(encoding="utf-8"))
    (ROOT / "README.md").write_text(f"# {data['name']}\n\n{data['line']}\n", encoding="utf-8")
    (ROOT / "tv.json").write_text(json.dumps(data["tv"], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("built README.md and tv.json")


if __name__ == "__main__":
    main()
