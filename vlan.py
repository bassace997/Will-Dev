import pytest
import yaml


@pytest.mark.parametrize("device", ["dummy"], indirect=False)
@pytest.mark.parametrize("connection", ["dummy"], indirect=True)

def verify_native_vlan(expected, actual):
    """
    Verify that the native VLAN on an interface matches expectation.
    """
    assert expected is not None, f"Expected native VLAN is missing in test data"
    assert actual is not None, f"Device did not report a native VLAN"

    assert str(expected) == str(actual), (
        f"Native VLAN mismatch: expected {expected}, got {actual}"
    )
    
def verify_allowed_vlans(expected, actual):
    """
    Verify that the allowed VLANs on an interface matches expectation.
    """
    assert expected is not None, f"Expected allowed VLANs are missing in test data"
    assert actual is not None, f"Device did not report allowed VLANs"

    assert str(expected) == str(actual), (
        f"Allowed VLANs mismatch: expected {expected}, got {actual}"
    )
    
def verify_vlan_status(expected, actual):
    """
    Verify that the VLAN status matches expectation.
    """
    assert expected is not None, f"Expected VLAN status is missing in test data"
    assert actual is not None, f"Device did not report VLAN status"

    assert str(expected) == str(actual), (
        f"VLAN status mismatch: expected {expected}, got {actual}"
    )
    