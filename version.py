import pytest
import re


def test_cisco_version(connection):
    """Check Cisco device software version using an existing connection."""
    device = connection.device
    # Use send_command_timing for show version to avoid timeout issues
    output = connection.send_command_timing("show version")

    # Extract version string using regex (example for IOS-XE)
    match = re.search(r"Version\s+([\d.]+)", output)
    if match:
        actual_version = match.group(1)
    else:
        pytest.fail(f"Could not parse version from {device['ip']}")

    expected_version = device.get("expected_version")
    assert expected_version in output, (
        f"Expected {expected_version}, but found {actual_version} on {device['ip']}"
    )
