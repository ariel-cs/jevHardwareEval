"""Command-line entry point for jevbench."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from jevbench.sysinfo import collect_machine


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="jevbench", description="Benchmark do Jev em CPU")
    sub = parser.add_subparsers(dest="command", required=True)

    sysinfo = sub.add_parser("sysinfo", help="coleta metadados da máquina")
    sysinfo.add_argument("--machine", required=True, help="identificador da máquina, ex. C1")
    sysinfo.add_argument(
        "--out", type=Path, default=None, help="grava machine.json no caminho dado"
    )
    sysinfo.add_argument("--notes", default="", help="observações livres")

    validate = sub.add_parser("validate", help="valida os JSON de results/")
    validate.add_argument("--root", type=Path, default=Path("results"))
    return parser


def cmd_sysinfo(args: argparse.Namespace) -> int:
    machine = collect_machine(args.machine, notes=args.notes)
    text = json.dumps(machine, ensure_ascii=False, indent=2, sort_keys=True)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)
    return 0


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "sysinfo":
        return cmd_sysinfo(args)
    if args.command == "validate":
        checked, errors = validate_results(args.root)
        for error in errors:
            print(error)
        print(f"{checked} arquivo(s) válido(s), {len(errors)} erro(s)")
        return 1 if errors else 0
    return 2


def validate_results(root: Path) -> tuple[int, list[str]]:
    """Validate every machine.json and e*.json below ``root``."""
    from jevbench.io import load_and_validate

    schemas = Path(__file__).resolve().parents[2] / "schemas"
    errors: list[str] = []
    checked = 0
    for path in sorted(root.rglob("*.json")):
        name = path.name
        if name == "machine.json":
            schema = schemas / "machine.schema.json"
        elif name.startswith("e") and name.endswith(".json"):
            schema = schemas / "result.schema.json"
        elif name == "summary.json":
            schema = schemas / "summary.schema.json"
        else:
            continue
        try:
            load_and_validate(path, schema)
            checked += 1
        except Exception as exc:  # noqa: BLE001 - report the concrete validation error
            errors.append(f"{path}: {exc}")
    return checked, errors
