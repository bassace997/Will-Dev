import pytest
import yaml

@pytest.mark.parametrize("device", ["dummy"], indirect=False)
@pytest.mark.parametrize("connection", ["dummy"], indirect=True)

def test_portchannel(devices, connection):
    """Verify the device software version matches the expected value."""
    for device in devices:
        conn = request.getfixturevalue("connection")
        output = conn.send_command("show port-channel summary")
        print(output)
        
        
def verify_portchannel_status(expected, actual):
    """
    Verify that the port channel status matches expectation.
    """
    assert expected is not None, f"Expected port channel status is missing in test data"
    assert actual is not None, f"Device did not report port channel status"

    assert str(expected) == str(actual), (
        f"Port channel status mismatch: expected {expected}, got {actual}"
    )
    
def verify_portchannel_members(expected, actual):
    """
    Verify that the port channel members matches expectation.
    """
    assert expected is not None, f"Expected port channel members is missing in test data"
    assert actual is not None, f"Device did not report port channel members"

    assert str(expected) == str(actual), (
        f"Port channel members mismatch: expected {expected}, got {actual}"
    )
    
def verify_portchannel_allowed_vlans(expected, actual):
    """
    Verify that the port channel allowed vlans matches expectation.
    """
    assert expected is not None, f"Expected port channel allowed vlans is missing in test data"
    assert actual is not None, f"Device did not report port channel allowed vlans"

    assert str(expected) == str(actual), (
        f"Port channel allowed vlans mismatch: expected {expected}, got {actual}"
    )
    
def verify_portchannel_native_vlan(expected, actual):        """
    Verify that the port channel native vlan matches expectation.
    """
    assert expected is not None, f"Expected port channel native vlan is missing in test data"
    assert actual is not None, f"Device did not report port channel native vlan"

    assert str(expected) == str(actual), (
        f"Port channel native vlan mismatch: expected {expected}, got {actual}"
    )