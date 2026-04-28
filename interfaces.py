import re
import ipaddress

def test_interface_status(connection):
    """Check interface admin/protocol status against expected values for a single device."""
    device = connection.device
    output = connection.send_command("show ip interface brief")

    # Parse output into dict {iface: (admin, protocol)}
    parsed = {}
    for line in output.splitlines():
        if "Interface" in line or "---" in line:
            continue
        parts = line.split()
        if len(parts) >= 6:
            parsed[parts[0]] = {
                "admin_status": parts[-2].lower(),
                "protocol_status": parts[-1].lower(),
            }

    # Compare with expected_interfaces from YAML
    for expected in device.get("expected_interfaces", []):
        iface = expected["name"]

        assert iface in parsed, f"{device['name']} missing interface {iface}"

        assert parsed[iface]["admin_status"] == expected["admin_status"].lower(), (
            f"{device['name']} {iface} admin mismatch: "
            f"expected {expected['admin_status']}, got {parsed[iface]['admin_status']}"
        )

        assert parsed[iface]["protocol_status"] == expected["protocol_status"].lower(), (
            f"{device['name']} {iface} protocol mismatch: "
            f"expected {expected['protocol_status']}, got {parsed[iface]['protocol_status']}"
        )


def toggle_interface(conn, interface_name):
    """
    Shut down and re-enable an interface, verifying admin status.
    """
    device = conn.device

    # Step 1: Shut down
    conn.send_config_set([f"interface {interface_name}", "shutdown"])

    # Step 2: Verify admin down
    output = conn.send_command("show ip interface brief")
    match = re.search(rf"^{interface_name}\s+\S+\s+\S+\s+(\S+)\s+(\S+)", output, re.MULTILINE)
    assert match, f"{device['name']} missing interface {interface_name}"

    admin_status, protocol_status = match.group(1).lower(), match.group(2).lower()
    assert admin_status == "administratively", (
        f"{device['name']} {interface_name} not admin down (got {admin_status})"
    )

    # Step 3: Bring it back up
    conn.send_config_set([f"interface {interface_name}", "no shutdown"])

    # Step 4: Verify admin up
    output = conn.send_command("show ip interface brief")
    match = re.search(rf"^{interface_name}\s+\S+\s+\S+\s+(\S+)\s+(\S+)", output, re.MULTILINE)
    assert match, f"{device['name']} missing interface {interface_name} after no shut"

    admin_status, protocol_status = match.group(1).lower(), match.group(2).lower()
    assert admin_status == "up", (
        f"{device['name']} {interface_name} not admin up (got {admin_status})"
    )


def test_interface_ip(connection):
    """Check interface IP address and mask using 'show interface <iface>'."""
    device = connection.device

    for expected in device.get("expected_interfaces", []):
        iface = expected["name"]
        expected_ip = expected.get("ip_address", "unassigned").lower()

        # Run detailed interface command
        output = connection.send_command(f"show interface {iface}")

        # Extract "Internet address is X.X.X.X/YY"
        match = re.search(r"Internet address is (\S+)", output)
        assert match, (
            f"{device['name']} {iface} has no IP address configured "
            f"(expected {expected_ip})"
        )

        actual_cidr = match.group(1).lower()

        # If YAML expects a subnet (CIDR)
        if "/" in expected_ip:
            expected_network = ipaddress.ip_network(expected_ip, strict=False)
            actual_ip = ipaddress.ip_interface(actual_cidr).ip

            assert actual_ip in expected_network, (
                f"{device['name']} {iface} IP mismatch: "
                f"{actual_ip} not in expected subnet {expected_ip}"
            )

        else:
            # YAML expects an exact IP
            actual_ip = actual_cidr.split("/")[0]
            assert actual_ip == expected_ip, (
                f"{device['name']} {iface} IP mismatch: "
                f"expected {expected_ip}, got {actual_ip}"
            )