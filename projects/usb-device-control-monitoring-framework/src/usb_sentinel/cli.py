"""Command-line interface for the USB Device Control & Monitoring Framework."""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

from . import __version__
from .core import collect_inventory, evaluate_device, monitor_devices


def _load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise SystemExit(f"Could not read JSON file {path}: {exc}") from exc


def _write_json(value: Any, output: str | None) -> None:
    rendered = json.dumps(value, indent=2, sort_keys=True)
    if output:
        Path(output).write_text(rendered + "\n", encoding="utf-8")
    else:
        print(rendered)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="usb-device-framework", description="USB Device Control & Monitoring Framework (policy simulation only)")
    parser.add_argument("--version", action="version", version=f"USB Device Control & Monitoring Framework {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    inventory = sub.add_parser("inventory", help="List detected USB storage devices")
    inventory.add_argument("--output")

    evaluate = sub.add_parser("evaluate", help="Evaluate a captured inventory against a policy (simulation only)")
    evaluate.add_argument("--policy", type=Path, required=True)
    evaluate.add_argument("--input", type=Path, help="Inventory JSON; omit to collect locally")
    evaluate.add_argument("--output")

    monitor = sub.add_parser("monitor", help="Poll for USB connect/disconnect events for a bounded duration")
    monitor.add_argument("--interval", type=float, default=2.0)
    monitor.add_argument("--duration", type=float, required=True)
    monitor.add_argument("--output", required=True, help="JSON Lines event log path")

    args = parser.parse_args(argv)
    if args.command == "inventory":
        devices = [device.to_dict() for device in collect_inventory()]
        _write_json({"generated_at": time.time(), "devices": devices}, args.output)
        return 0
    if args.command == "evaluate":
        policy = _load_json(args.policy)
        if args.input:
            snapshot = _load_json(args.input)
            devices = snapshot.get("devices", [])
        else:
            devices = [device.to_dict() for device in collect_inventory()]
        decisions = [evaluate_device(device, policy) for device in devices]
        _write_json({"mode": "SIMULATION_ONLY", "decisions": decisions}, args.output)
        return 0
    if args.command == "monitor":
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        def emit(event: dict[str, Any]) -> None:
            with output_path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(event, sort_keys=True) + "\n")
        monitor_devices(collect_inventory, args.interval, args.duration, emit)
        print(f"Monitoring finished. Events appended to {output_path}")
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
