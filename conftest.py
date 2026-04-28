import pytest
import yaml
from netmiko import ConnectHandler

@pytest.fixture(scope="session")
def devices():
    """Load device inventory from YAML file once per test session."""
    with open("devices.yaml") as f:
        config = yaml.safe_load(f)
    return config


@pytest.fixture
def connection(request):
    device = request.param

    netmiko_keys = {
        "device_type", "ip", "host", "username", "password",
        "secret", "port", "timeout", "global_delay_factor"
    }

    netmiko_params = {k: v for k, v in device.items() if k in netmiko_keys}
    
    # Set default timeout if not provided
    if "timeout" not in netmiko_params:
        netmiko_params["timeout"] = 30
    
    # Handle enable_secret (map to secret if secret not provided)
    if "secret" not in netmiko_params and "enable_secret" in device:
        netmiko_params["secret"] = device["enable_secret"]

    conn = ConnectHandler(**netmiko_params)

    # Attach the YAML device dict to the connection object
    conn.device = device

    conn.enable()
    yield conn
    conn.disconnect()
