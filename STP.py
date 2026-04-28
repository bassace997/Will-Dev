import pytest
import re

@pytest.mark.parametrize("device", ["dummy"], indirect=False)
@pytest.mark.parametrize("connection", ["dummy"], indirect=True)

def test_stp_root(devices, connection):
    """Verify which switch is the STP root for each VLAN."""
    for device in devices:
        conn = request.getfixturevalue("connection")

        for vlan_entry in device.get("expected_stp_root", []):
            vlan = vlan_entry["vlan"]

            output = conn.send_command(f"show spanning-tree vlan {vlan}")

            # Extract Root ID and Bridge ID MAC addresses
            root_match = re.search(r"Root ID.*?Address\s+([0-9a-f\.]+)", output, re.I | re.S)
            bridge_match = re.search(r"Bridge ID.*?Address\s+([0-9a-f\.]+)", output, re.I | re.S)

            assert root_match, f"{device['name']} missing Root ID for VLAN {vlan}"
            assert bridge_match, f"{device['name']} missing Bridge ID for VLAN {vlan}"

            root_mac = root_match.group(1).lower()
            bridge_mac = bridge_match.group(1).lower()

            # Switch is root if Root ID == Bridge ID
            assert root_mac == bridge_mac, (
                f"{device['name']} should be STP root for VLAN {vlan}, "
                f"but root is {root_mac} instead of {bridge_mac}"
            )

