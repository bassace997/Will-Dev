import pytest

@pytest.mark.parametrize("device", ["dummy"], indirect=False)
@pytest.mark.parametrize("connection", ["dummy"], indirect=True)

def test_trunk(devices, connection):
    """Verify the device software version matches the expected value."""
    for device in devices:
        conn = request.getfixturevalue("connection")
        output = conn.send_command("show running-config | include interface")
        print(output)
        
def verify_trunk_status(expected, actual):
    """
    Verify that the trunk status matches expectation.
    """
    assert expected is not None, f"Expected trunk status is missing in test data"
    assert actual is not None, f"Device did not report trunk status"

    assert str(expected) == str(actual), (
        f"Trunk status mismatch: expected {expected}, got {actual}"
    )