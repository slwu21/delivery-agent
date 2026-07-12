import argparse
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NAMES = (
    "auditing-delivery",
    "executing-delivery",
    "orchestrating-delivery",
    "planning-delivery",
)
DESCRIPTIONS = {
    "auditing-delivery": "Review implementation against specification, quality, verification, conditional artifacts, repair loops, and final evidence.",
    "executing-delivery": "Execute an approved delivery DAG with dependency-aware scheduling, failing-test-first implementation, and review handoff.",
    "orchestrating-delivery": "Route resumable delivery through planning, execution, review, verification, repair, and the human commit handoff.",
    "planning-delivery": "Turn a request into approved requirements, impact analysis, a dependency DAG, acceptance evidence, and conditional artifacts.",
}


def _frontmatter(source: str) -> tuple[dict[str, str], str]:
    first, metadata, body = source.split("---", 2)
    if first.strip():
        raise ValueError("skill must start with frontmatter")
    fields = {}
    for line in metadata.strip().splitlines():
        key, value = line.split(":", 1)
        fields[key.strip()] = value.strip()
    return fields, body.lstrip()


def render_skill(root: Path, name: str) -> str:
    source = (root / f"skills/{name}/SKILL.md").read_text()
    fields, body = _frontmatter(source)
    description = DESCRIPTIONS[name]
    if "\n" in description or len(description) > 160:
        raise ValueError(f"OpenClaw description invalid: {name}")
    return (
        "---\n"
        f"name: {fields['name']}\n"
        f'description: "{description}"\n'
        "homepage: https://github.com/slwu21/delivery-agent\n"
        "license: MIT\n"
        "---\n\n"
        + body
    )


def build(root: Path, check: bool) -> list[Path]:
    stale = []
    for name in NAMES:
        relative = Path(f".openclaw/skills/{name}/SKILL.md")
        target = root / relative
        content = render_skill(root, name)
        if target.exists() and target.read_text() == content:
            continue
        if check:
            stale.append(relative)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content)
    return stale


def main() -> int:
    parser = argparse.ArgumentParser(description="Build OpenClaw skill packages")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    stale = build(args.root.resolve(), args.check)
    if stale:
        print("stale OpenClaw skills:")
        for path in stale:
            print(path)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
