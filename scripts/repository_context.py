from __future__ import annotations

import argparse
from pathlib import Path


def exploration_strategy(repo_root: Path) -> str:
    if (repo_root / ".codegraph").is_dir():
        return "codegraph-first"
    return "fallback"


def main() -> int:
    parser = argparse.ArgumentParser(description="Select repository exploration strategy")
    parser.add_argument("repo_root", type=Path)
    args = parser.parse_args()
    print(exploration_strategy(args.repo_root))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
