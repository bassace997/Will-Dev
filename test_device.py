import pytest
import yaml
import interfaces
import version
import bgp
import ospf
import provisioning


# Load devices from YAML file for parametrizing the connection fixture.
with open("devices.yaml") as f:
    _config = yaml.safe_load(f)
DEVICES = _config

    
@pytest.mark.parametrize("device", DEVICES)
def test_provision(device):
    provisioning.zero_touch_provision(device, provisioning.configure_device)

@pytest.mark.parametrize("connection", DEVICES, indirect=True)
def test_version(connection):
    """Verify the device software version matches the expected value."""
    version.test_cisco_version(connection)


@pytest.mark.parametrize("connection", DEVICES, indirect=True)
def test_interface_state(connection):
    """Check interface admin/protocol status against expected values."""
    interfaces.test_interface_status(connection)


@pytest.mark.parametrize("connection", DEVICES, indirect=True)
def test_bgp(connection):
    """Verify the configured BGP configuration and neighbors for each device."""
    bgp.test_bgp_as_number(connection)
    bgp.test_bgp_neighbors(connection)


@pytest.mark.parametrize("connection", DEVICES, indirect=True)
def test_ospf(connection):
    """Verify the configured OSPF configuration and neighbors for each device."""
    ospf.test_ospf_neighbors(connection)


@pytest.mark.parametrize("device", DEVICES)
def test_revert_config(device):
    provisioning.zero_touch_provision(device, provisioning.configure_device) 
