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
    sysinfo.add_argument("--out", type=Path, default=None, help="grava machine.json no caminho dado")
    sysinfo.add_argument("--notes", default="", help="observações livres")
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
    return 2
