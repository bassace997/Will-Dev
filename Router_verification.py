import pytest
import yaml
import interfaces
import version
import bgp
import ospf
from provisioning import wipe_all_devices, configure_device, zero_touch_provision

# Load devices from YAML file for parametrizing the connection fixture.
with open("devices.yaml") as f:
    _config = yaml.safe_load(f)
DEVICES = _config


def test_wipe_all():
    wipe_all_devices("devices.yaml")

def test_zero_touch_provision(device):
    zero_touch_provision(device, configure_device)

@pytest.mark.parametrize("device", DEVICES)
def test_configure_single_device(device):
    configure_device(device)

@pytest.mark.parametrize("connection", DEVICES, indirect=True)
def test_version(connection):
    """Verify the device software version matches the expected value."""
    version.test_cisco_version(connection)


@pytest.mark.parametrize("connection", DEVICES, indirect=True)
def test_interface_state(connection):
    """Check interface admin/protocol status against expected values."""
    interfaces.test_interface_status(connection)
    
@pytest.mark.parametrize("connection", DEVICES, indirect=True)
def test_interface_ip(connection):
    """Check interface IP address against expected values."""
    interfaces.test_interface_ip(connection)


@pytest.mark.parametrize("connection", DEVICES, indirect=True)
def test_toggle_interface(connection):
    """Test shutting down and re-enabling an interface."""
    device = connection.device
    interfaces.toggle_interface(connection, device["expected_interfaces"][1]["name"])


@pytest.mark.parametrize("connection", DEVICES, indirect=True)
def test_bgp(connection):
    """Verify the configured BGP configuration and neighbors for each device."""
    bgp.test_bgp_as_number(connection)
    bgp.test_bgp_neighbors(connection)


@pytest.mark.parametrize("connection", DEVICES, indirect=True)
def test_ospf(connection):
    """Verify the configured OSPF configuration and neighbors for each device."""
    ospf.test_ospf_neighbors(connection)
