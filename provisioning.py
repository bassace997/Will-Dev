import yaml
from netmiko import ConnectHandler
from time import sleep


def wipe_device(device):
    """
    Completely erase startup-config and reload the router.
    Works for Cisco IOS via Telnet.
    """
    print(f"\n=== WIPING {device['name']} ===")

    params = {
        "device_type": device["device_type"],
        "ip": device["ip"],
        "port": device["port"],
        "username": device["username"],
        "password": device["password"],
        "secret": device.get("enable_secret", ""),   # <-- ENABLE PASSWORD SUPPORT
        "timeout": 30,
    }

    conn = ConnectHandler(**params)

    # Enter enable mode using YAML secret
    conn.enable()

    print(f"Erasing startup-config on {device['name']}...")
    output = conn.send_command_timing("write erase", delay_factor=3, max_loops=100)

    if "confirm" in output.lower() or "erase" in output.lower():
        sleep(1)
        conn.send_command_timing("\n", delay_factor=2, max_loops=50)

    print(f"Reloading {device['name']}...")
    output = conn.send_command_timing("reload", delay_factor=3, max_loops=100)

    if "confirm" in output.lower() or "reload" in output.lower():
        sleep(1)
        conn.send_command_timing("\n", delay_factor=2, max_loops=50)

    # Telnet session will drop here
    sleep(2)
    try:
        conn.disconnect()
    except Exception:
        pass

    print(f"=== {device['name']} wiped and rebooting ===")


def wipe_all_devices(yaml_file):
    """
    Load YAML and wipe every router listed.
    """
    with open(yaml_file) as f:
        devices = yaml.safe_load(f)

    for device in devices:
        wipe_device(device)

def load_devices(yaml_file):
    """Load YAML inventory and return list of device dicts."""
    with open(yaml_file) as f:
        data = yaml.safe_load(f)
    return data

def bootstrap_device(device):
    """
    Connect to a freshly wiped Cisco IOS router (no credentials),
    bypass setup dialog, push minimal bootstrap config using YAML hostname.
    """
    print(f"\n=== BOOTSTRAPPING {device['name']} ===")

    params = {
        "device_type": "cisco_ios_telnet",
        "ip": device["ip"],
        "port": device["port"],
        "username": "",
        "password": "",
        "session_log": f"bootstrap_{device['name']}.log",
        "timeout": 30,
    }

    conn = ConnectHandler(**params)

    # Handle setup dialog
    output = conn.read_channel()
    if "initial configuration dialog" in output.lower():
        conn.write_channel("no\n")
        sleep(1)

    conn.write_channel("\n")
    sleep(1)

    # Enter enable mode (no password yet)
    conn.enable()

    # --- Use secret from YAML ---
    enable_secret = device.get("secret", "password123")

    bootstrap_cfg = [
        f"hostname {device['name']}",
        f"enable secret {enable_secret}",
        "line vty 0 4",
        f" password {device['password']}",
        " login",
        "end",
    ]

    print(f"Pushing bootstrap config to {device['name']}...")
    conn.send_config_set(bootstrap_cfg)

    # Save config
    try:
        conn.send_command_timing("write memory", delay_factor=2, max_loops=50)
    except Exception as e:
        print(f"Warning: Could not save config (may be expected): {e}")

    conn.disconnect()

    print(f"=== BOOTSTRAP COMPLETE for {device['name']} ===")

    # Ensure device dict reflects the actual enable secret
    device["secret"] = enable_secret

def zero_touch_provision(device, full_config_function):
    """
    Wipe → Bootstrap → Full YAML config.
    """
    print(f"\n=== ZERO TOUCH PROVISIONING {device['name']} ===")

    # 1. Wipe device
    wipe_device(device)

    # 2. Wait for reboot
    print(f"Waiting for {device['name']} to reboot...")
    sleep(45)

    # 3. Bootstrap device (this sets device["secret"])
    bootstrap_device(device)

    # 4. Wait for bootstrap config to take effect
    sleep(5)

    # 5. Reconnect with normal credentials and push full config
    full_config_function(device)

    print(f"=== {device['name']} FULLY PROVISIONED ===")



def build_interface_config(interface):
    """
    Build IOS config lines for a single interface block.
    Supports:
      - admin up/down
      - IP address
    """
    cfg = [f"interface {interface['name']}"]

    # IP address
    if "ip_address" in interface:
        ip, mask = interface["ip_address"].split("/")
        # Convert CIDR to dotted mask
        mask_int = int(mask)
        mask_bin = (0xffffffff >> (32 - mask_int)) << (32 - mask_int)
        dotted_mask = ".".join(str((mask_bin >> (i * 8)) & 0xff) for i in [3, 2, 1, 0])
        cfg.append(f"ip address {ip} {dotted_mask}")

    # Admin status
    if interface.get("admin_status", "").lower() == "up":
        cfg.append("no shutdown")
    else:
        cfg.append("shutdown")

    return cfg


def build_bgp_config(asn, neighbors):
    """
    Build BGP config for a router.
    """
    cfg = [f"router bgp {asn}"]
    for nbr in neighbors:
        cfg.append(f"neighbor {nbr['neighbor']} remote-as {asn}")  # same-AS iBGP
    return cfg


import ipaddress

def build_ospf_config(device):
    """
    Build full OSPF config including:
    - Loopback interface
    - Router ID
    - Networks
    - Neighbors
    - Per-interface OSPF settings
    """
    cfg = []

    ospf = device.get("ospf")
    if not ospf:
        return cfg

    # --- Loopback interface ---
    if "loopback" in device:
        lo = device["loopback"]
        ip, mask = lo["ip"].split("/")
        mask_int = int(mask)
        mask_bin = (0xffffffff >> (32 - mask_int)) << (32 - mask_int)
        dotted_mask = ".".join(str((mask_bin >> (i * 8)) & 0xff) for i in [3, 2, 1, 0])

        cfg.extend([
            f"interface {lo['name']}",
            f" ip address {ip} {dotted_mask}",
            " no shutdown",
        ])

    # --- Per-interface OSPF settings ---
    for iface in device.get("ospf_interfaces", []):
        cfg.append(f"interface {iface['name']}")

        # Area assignment
        if "area" in iface:
            cfg.append(f" ip ospf 1 area {iface['area']}")

        # Network type
        if "network_type" in iface:
            cfg.append(f" ip ospf network {iface['network_type']}")

        # Cost
        if "cost" in iface:
            cfg.append(f" ip ospf cost {iface['cost']}")

        # Passive interface
        if iface.get("passive", False):
            cfg.append(" ip ospf passive-interface")

    # --- OSPF router config ---
    cfg.append("router ospf 1")

    # Router ID
    if "router_id" in ospf:
        cfg.append(f" router-id {ospf['router_id']}")

    # Networks
    for net in ospf.get("networks", []):
        network = ipaddress.ip_network(net, strict=False)
        cfg.append(
            f" network {network.network_address} {network.hostmask} area {ospf['area']}"
        )

    # Neighbors (NBMA or p2mp)
    for nbr in ospf.get("neighbors", []):
        cfg.append(f" neighbor {nbr}")

    return cfg



def configure_device(device):
    """
    Connect to a device and push configuration based on YAML.
    """
    print(f"\n=== Connecting to {device['name']} ===")

    params = {
        "device_type": device["device_type"],
        "ip": device["ip"],
        "port": device["port"],
        "username": device["username"],
        "password": device["password"],
        "secret": device.get("enable_secret", device.get("secret", "")),
        "timeout": 30,
    }

    conn = ConnectHandler(**params)
    conn.enable()

    full_config = []

    # Interfaces
    for iface in device.get("expected_interfaces", []):
        full_config.extend(build_interface_config(iface))

        # BGP (per interface if specified)
        if "expected_bgp_as" in iface:
            full_config.extend(
                build_bgp_config(
                    iface["expected_bgp_as"],
                    iface.get("expected_bgp_neighbors", [])
                )
            )

    # OSPF config (device-level, not per interface)
    full_config.extend(build_ospf_config(device))

    print(f"Sending config to {device['name']}...")
    # cmd_verify=False helps avoid timeouts on large configs
    output = conn.send_config_set(full_config, cmd_verify=False)
    print(output)

    # Use send_command_timing instead of save_config() to avoid timeout issues
    try:
        conn.send_command_timing("write memory", delay_factor=2, max_loops=50)
    except Exception as e:
        print(f"Warning: Could not save config (may be expected): {e}")
    conn.disconnect()
    print(f"=== {device['name']} configured ===")


def configure_all(yaml_file):
    """Load YAML and configure all routers."""
    devices = load_devices(yaml_file)
    for device in devices:
        configure_device(device)

def apply_boot_config(device):
    """
    Configure the router to load a specific config file from flash on every boot.
    Uses the 'boot_config' field from the YAML inventory.
    """
    boot_file = device.get("boot_config")
    if not boot_file:
        print(f"No boot_config defined for {device['name']}, skipping boot config setup.")
        return

    print(f"\n=== APPLYING BOOT CONFIG FOR {device['name']} ===")

    params = {
        "device_type": device["device_type"],
        "ip": device["ip"],
        "port": device["port"],
        "username": device["username"],
        "password": device["password"],
        "secret": device["enable_secret"],
        "timeout": 30,
    }

    conn = ConnectHandler(**params)
    conn.enable()

    cfg = [
        "no service config",
        "no boot network",
        f"boot config {boot_file}",
    ]

    print(f"Setting boot config on {device['name']} to load {boot_file}...")
    conn.send_config_set(cfg)

    try:
        conn.send_command_timing("write memory")
    except Exception as e:
        print(f"Warning: Could not save boot config: {e}")

    conn.disconnect()

    print(f"=== BOOT CONFIG APPLIED FOR {device['name']} ===")
