"""Core data model, inventory collection, monitoring, and policy evaluation."""

from __future__ import annotations

import hashlib
import json
import platform
import re
import subprocess
import time
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Iterable


@dataclass(frozen=True)
class UsbDevice:
    device_id: str
    vendor_id: str | None
    product_id: str | None
    manufacturer: str | None
    product: str | None
    serial_sha256: str | None
    device_node: str | None
    sysfs_path: str | None
    mount_points: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["mount_points"] = list(self.mount_points)
        return value


def _stable_id(vendor_id: str | None, product_id: str | None, serial: str | None, path: str) -> tuple[str, str | None]:
    serial_hash = hashlib.sha256(serial.encode("utf-8", "replace")).hexdigest() if serial else None
    material = "|".join((vendor_id or "", product_id or "", serial_hash or path))
    return hashlib.sha256(material.encode("utf-8")).hexdigest()[:20], serial_hash


def _read_text(path: Path) -> str | None:
    try:
        value = path.read_text(encoding="utf-8", errors="replace").strip()
        return value or None
    except OSError:
        return None


def _find_usb_parent(path: Path) -> Path | None:
    for parent in (path, *path.parents):
        if (parent / "idVendor").exists() and (parent / "idProduct").exists():
            return parent
    return None


def inventory_linux(sys_class_block: Path = Path("/sys/class/block"), mounts_file: Path = Path("/proc/self/mounts")) -> list[UsbDevice]:
    """Collect removable USB-backed block devices from Linux sysfs; read-only."""
    mount_map: dict[str, list[str]] = {}
    try:
        for line in mounts_file.read_text(encoding="utf-8", errors="replace").splitlines():
            fields = line.split()
            if len(fields) >= 2 and fields[0].startswith("/dev/"):
                mount_map.setdefault(fields[0], []).append(fields[1].replace("\\040", " "))
    except OSError:
        pass

    devices: list[UsbDevice] = []
    if not sys_class_block.exists():
        return devices
    for block in sorted(sys_class_block.iterdir()):
        removable = _read_text(block / "removable") == "1"
        try:
            resolved = (block / "device").resolve(strict=True)
        except OSError:
            resolved = block / "device"
        usb_parent = _find_usb_parent(resolved)
        if not removable and usb_parent is None:
            continue
        if usb_parent is None:
            continue
        vendor_id = _read_text(usb_parent / "idVendor")
        product_id = _read_text(usb_parent / "idProduct")
        manufacturer = _read_text(usb_parent / "manufacturer")
        product = _read_text(usb_parent / "product")
        serial = _read_text(usb_parent / "serial")
        node = f"/dev/{block.name}"
        device_id, serial_hash = _stable_id(vendor_id, product_id, serial, str(resolved))
        devices.append(UsbDevice(
            device_id=device_id,
            vendor_id=vendor_id.lower() if vendor_id else None,
            product_id=product_id.lower() if product_id else None,
            manufacturer=manufacturer,
            product=product,
            serial_sha256=serial_hash,
            device_node=node,
            sysfs_path=str(resolved),
            mount_points=tuple(mount_map.get(node, [])),
        ))
    return devices


def _parse_hex(pnp_id: str, token: str) -> str | None:
    match = re.search(rf"{token}_([0-9A-Fa-f]{{4}})", pnp_id)
    return match.group(1).lower() if match else None


def inventory_windows() -> list[UsbDevice]:
    """Use a fixed read-only PowerShell CIM query; no user data is uploaded."""
    script = (
        "Get-CimInstance Win32_DiskDrive -Filter \"InterfaceType='USB'\" | "
        "Select-Object Model,PNPDeviceID,SerialNumber,DeviceID | ConvertTo-Json -Compress"
    )
    completed = subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    if completed.returncode != 0:
        raise RuntimeError(f"PowerShell inventory failed: {completed.stderr.strip()[:300]}")
    output = completed.stdout.strip()
    if not output:
        return []
    data = json.loads(output)
    if isinstance(data, dict):
        data = [data]
    devices: list[UsbDevice] = []
    for item in data:
        pnp_id = str(item.get("PNPDeviceID") or "")
        vendor_id = _parse_hex(pnp_id, "VID")
        product_id = _parse_hex(pnp_id, "PID")
        serial = str(item.get("SerialNumber") or "").strip() or None
        path = str(item.get("DeviceID") or "")
        device_id, serial_hash = _stable_id(vendor_id, product_id, serial, path or pnp_id)
        devices.append(UsbDevice(
            device_id=device_id,
            vendor_id=vendor_id,
            product_id=product_id,
            manufacturer=None,
            product=str(item.get("Model") or "Unknown USB disk"),
            serial_sha256=serial_hash,
            device_node=path or None,
            sysfs_path=None,
            mount_points=(),
        ))
    return devices


def collect_inventory() -> list[UsbDevice]:
    system = platform.system().lower()
    if system == "linux":
        return inventory_linux()
    if system == "windows":
        return inventory_windows()
    raise NotImplementedError("USB Device Control & Monitoring Framework 0.2 supports Linux and Windows; macOS collection is not implemented.")


def evaluate_device(device: dict[str, Any], policy: dict[str, Any]) -> dict[str, Any]:
    """Evaluate one device against an explicit allow/deny policy; never enforce it."""
    blocked = policy.get("blocked_devices", [])
    allowed = policy.get("allowed_devices", [])

    def matches(rule: dict[str, Any]) -> bool:
        keys = ("vendor_id", "product_id", "serial_sha256")
        constraints = {key: str(rule[key]).lower() for key in keys if rule.get(key) is not None}
        if not constraints:
            return False
        return all(str(device.get(key) or "").lower() == expected for key, expected in constraints.items())

    if any(matches(rule) for rule in blocked if isinstance(rule, dict)):
        action, reason = "DENY", "Matched an explicit blocked-device rule."
    elif any(matches(rule) for rule in allowed if isinstance(rule, dict)):
        action, reason = "ALLOW", "Matched an explicit allowed-device rule."
    else:
        default = str(policy.get("default_action", "deny")).lower()
        action = "ALLOW" if default == "allow" else "DENY"
        reason = "No device rule matched; applied the configured default action."
    return {"device_id": device.get("device_id"), "decision": action, "reason": reason, "enforcement": "SIMULATION_ONLY"}


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def monitor_devices(
    collector: Callable[[], Iterable[UsbDevice]],
    interval: float,
    duration: float,
    emit: Callable[[dict[str, Any]], None],
) -> None:
    """Poll inventory and emit connect/disconnect records for a bounded duration."""
    if interval <= 0 or duration <= 0:
        raise ValueError("interval and duration must both be greater than zero")
    previous: dict[str, UsbDevice] = {}
    end_time = time.monotonic() + duration
    while True:
        current = {device.device_id: device for device in collector()}
        for device_id in sorted(current.keys() - previous.keys()):
            emit({"timestamp": utc_now(), "event": "usb_connected", "device": current[device_id].to_dict()})
        for device_id in sorted(previous.keys() - current.keys()):
            emit({"timestamp": utc_now(), "event": "usb_disconnected", "device": previous[device_id].to_dict()})
        previous = current
        remaining = end_time - time.monotonic()
        if remaining <= 0:
            break
        time.sleep(min(interval, remaining))
