import yaml
import pytest
from provisioning import wipe_all_devices, zero_touch_provision, configure_device

with open("devices.yaml") as f:
    DEVICES = yaml.safe_load(f)

@pytest.mark.parametrize("device", DEVICES)
def test_zero_touch_provision(device):
    zero_touch_provision(device, configure_device) 

@pytest.mark.parametrize("device", DEVICES)
def test_configure_single_device(device):
    configure_device(device)
