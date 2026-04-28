import re

def test_bgp_as_number(connection):
    """Verify the configured BGP AS number matches expected value for a single device."""
    device = connection.device
    output = connection.send_command("show running-config | include router bgp")

    # Parse AS number from line like: "router bgp 65001"
    match = re.search(r"router bgp (\d+)", output)
    actual_as = int(match.group(1)) if match else None

    expected_as = device.get("expected_bgp_as")
    assert actual_as == expected_as, (
        f"{device['name']} expected BGP AS {expected_as}, found {actual_as}"
    )


def test_bgp_neighbors(connection):
    """Verify BGP neighbors are in the expected state (e.g. Established) for a single device."""
    device = connection.device
    output = connection.send_command("show ip bgp summary")

    # Parse neighbor states
    neighbors = {}
    for line in output.splitlines():
        if re.match(r"^\d+\.\d+\.\d+\.\d+", line):  # starts with IP
            parts = line.split()
            if len(parts) >= 2:
                neighbor_ip = parts[0]
                # On Cisco, the last column is State/PfxRcd, which may be a word or a number.
                state_or_prefix = parts[-1]
                # If numeric, it's prefix count (means Established)
                state = "established" if state_or_prefix.isdigit() else state_or_prefix.lower()
                neighbors[neighbor_ip] = state

    # Compare with expected neighbors from YAML
    for expected in device.get("expected_bgp_neighbors", []):
        ip = expected["neighbor"]
        expected_state = expected["state"].lower()
        assert ip in neighbors, f"{device['name']} missing neighbor {ip}"
        assert neighbors[ip] == expected_state, (
            f"{device['name']} neighbor {ip} expected {expected_state}, got {neighbors[ip]}"
        )