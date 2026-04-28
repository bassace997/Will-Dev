import pytest
import re
import yaml
import STP
import interfaces
import version
import vlan
import trunk
import portchannel  

with open("STP.yaml") as f:
    _config = yaml.safe_load(f)
DEVICES = _config["devices"]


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
def test_stp_root(devices, connection):
    """Verify which switch is the STP root for each VLAN."""
    STP.test_stp_root(DEVICES, connection)