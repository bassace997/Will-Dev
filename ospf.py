import pytest
import re

@pytest.mark.parametrize("device", ["dummy"], indirect=False)
@pytest.mark.parametrize("connection", ["dummy"], indirect=True)

def test_ospf_neighbors(connection):
    """Verify OSPF neighbors are in the expected state (e.g. FULL, 2WAY) for a single device."""
    device = connection.device
    output = connection.send_command("show ip ospf neighbor")

    # Parse neighbor states
    neighbors = {}
    for line in output.splitlines():
        if re.match(r"^\d+\.\d+\.\d+\.\d+", line):  # starts with neighbor IP
            parts = line.split()
            if len(parts) >= 5:
                neighbor_ip = parts[0]
                state = parts[1].lower()  # e.g. FULL/2WAY/INIT
                neighbors[neighbor_ip] = state

    # Compare with expected neighbors from YAML
    for expected in device.get("expected_ospf_neighbors", []):
        ip = expected["neighbor"]
        expected_state = expected["state"].lower()
        assert ip in neighbors, f"{device['name']} missing OSPF neighbor {ip}"
        assert neighbors[ip] == expected_state, (
            f"{device['name']} OSPF neighbor {ip} expected {expected_state}, got {neighbors[ip]}"
        )

