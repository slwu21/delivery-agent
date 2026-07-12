import argparse
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def _wrap(root: Path, content: str, output_format: str) -> str:
    template_path = root / "adapters/templates" / f"{output_format}.md"
    if not template_path.is_file():
        raise ValueError(f"unsupported adapter format: {output_format}")
    template = template_path.read_text()
    if template.count("{{content}}") != 1:
        raise ValueError(f"adapter template must contain one content marker: {template_path}")
    return template.replace("{{content}}", content.strip()).rstrip() + "\n"


def render_outputs(root: Path) -> dict[Path, str]:
    core = (root / "core/delivery-agent.md").read_text()
    payload = json.loads((root / "adapters/hosts.json").read_text())
    outputs: dict[Path, str] = {}
    for host in payload["hosts"]:
        if not host.get("generated", False):
            continue
        path = Path(host["adapter"])
        rendered = _wrap(root, core, host["format"])
        previous = outputs.setdefault(path, rendered)
        if previous != rendered:
            raise ValueError(f"conflicting output for {path}")
    return outputs


def generate(root: Path, check: bool) -> list[Path]:
    stale: list[Path] = []
    for relative, content in sorted(render_outputs(root).items(), key=lambda item: str(item[0])):
        target = root / relative
        if target.exists() and target.read_text() == content:
            continue
        if check:
            stale.append(relative)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content)
    return stale


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate instruction-tier adapters")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    stale = generate(args.root.resolve(), args.check)
    if stale:
        print("stale generated adapters:")
        for path in stale:
            print(path)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
