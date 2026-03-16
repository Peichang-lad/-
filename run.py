import argparse
import os
import sys

from eco_tool.config import ProjectConfig
from eco_tool.pipeline import run_project
from eco_tool.utils import read_json


def main() -> int:
    parser = argparse.ArgumentParser(description="Ecological sensitivity evaluation tool")
    parser.add_argument("--config", required=True, help="Path to project config JSON")
    args = parser.parse_args()

    config_path = os.path.abspath(args.config)
    data = read_json(config_path)
    config = ProjectConfig.from_dict(data)

    outputs = run_project(config)
    print("Outputs:")
    for key, path in outputs.items():
        print(f"{key}: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
