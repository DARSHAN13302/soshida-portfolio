import json
from pathlib import Path

import pytest

from usb_sentinel.core import UsbDevice, evaluate_device, inventory_linux, monitor_devices


def sample_device(device_id="demo", vendor="0781", product="5581"):
    return {
        "device_id": device_id,
        "vendor_id": vendor,
        "product_id": product,
        "serial_sha256": None,
    }


def test_allowed_device_matches_vendor_and_product():
    policy = {"default_action": "deny", "allowed_devices": [{"vendor_id": "0781", "product_id": "5581"}]}
    decision = evaluate_device(sample_device(), policy)
    assert decision["decision"] == "ALLOW"
    assert decision["enforcement"] == "SIMULATION_ONLY"


def test_default_deny_for_unknown_device():
    decision = evaluate_device(sample_device(vendor="abcd", product="1234"), {"default_action": "deny"})
    assert decision["decision"] == "DENY"


def test_block_rule_overrides_allow_rule():
    policy = {
        "default_action": "deny",
        "allowed_devices": [{"vendor_id": "0781"}],
        "blocked_devices": [{"vendor_id": "0781", "product_id": "5581"}],
    }
    assert evaluate_device(sample_device(), policy)["decision"] == "DENY"


def test_empty_rule_does_not_match_everything():
    decision = evaluate_device(sample_device(), {"default_action": "allow", "allowed_devices": [{}]})
    assert decision["decision"] == "ALLOW"
    assert "default" in decision["reason"].lower()


def test_linux_inventory_reads_fixture_sysfs(tmp_path: Path):
    block = tmp_path / "class" / "block" / "sdb"
    device = tmp_path / "devices" / "pci" / "usb1" / "1-1"
    block.mkdir(parents=True)
    (device / "idVendor").parent.mkdir(parents=True, exist_ok=True)
    (device / "idVendor").write_text("0781\n")
    (device / "idProduct").write_text("5581\n")
    (device / "manufacturer").write_text("Example\n")
    (device / "product").write_text("Storage\n")
    (device / "serial").write_text("serial-123\n")
    (block / "removable").write_text("1\n")
    (block / "device").symlink_to(device)
    mounts = tmp_path / "mounts"
    mounts.write_text("/dev/sdb /media/example vfat rw 0 0\n")

    devices = inventory_linux(tmp_path / "class" / "block", mounts)
    assert len(devices) == 1
    assert devices[0].vendor_id == "0781"
    assert devices[0].product_id == "5581"
    assert devices[0].serial_sha256
    assert "/media/example" in devices[0].mount_points
    assert "serial-123" not in json.dumps(devices[0].to_dict())


def test_monitor_emits_connect_and_disconnect_events():
    device = UsbDevice("id-1", "0781", "5581", None, "USB", None, "/dev/sdb", None)
    snapshots = iter([[device], []])
    last = []
    def collector():
        nonlocal last
        try:
            last = next(snapshots)
        except StopIteration:
            pass
        return last
    events = []
    monitor_devices(collector, interval=0.001, duration=0.003, emit=events.append)
    assert [event["event"] for event in events] == ["usb_connected", "usb_disconnected"]


def test_monitor_rejects_unbounded_or_invalid_duration():
    import pytest
    with pytest.raises(ValueError):
        monitor_devices(lambda: [], interval=0, duration=1, emit=lambda _: None)
