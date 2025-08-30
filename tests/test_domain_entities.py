from datetime import datetime

from owlnest.domain.entities import (
    DeviceCommand,
    DeviceFunction,
    DeviceState,
    DeviceStatus,
    DeviceType,
    TuyaDevice,
)


class TestDeviceType:
    def test_device_type_values(self):
        assert DeviceType.LIGHT == "light"
        assert DeviceType.SWITCH == "switch"
        assert DeviceType.PLUG == "plug"
        assert DeviceType.SENSOR == "sensor"
        assert DeviceType.THERMOSTAT == "thermostat"
        assert DeviceType.CAMERA == "camera"
        assert DeviceType.LOCK == "lock"
        assert DeviceType.CURTAIN == "curtain"
        assert DeviceType.FAN == "fan"
        assert DeviceType.VACUUM == "vacuum"


class TestDeviceStatus:
    def test_device_status_values(self):
        assert DeviceStatus.ONLINE == "online"
        assert DeviceStatus.OFFLINE == "offline"
        assert DeviceStatus.UNKNOWN == "unknown"


class TestDeviceFunction:
    def test_device_function_creation(self):
        func = DeviceFunction(
            code="switch_1",
            name="Power Switch",
            type="bool",
            values={"on": True, "off": False},
            description="Controls power state",
        )
        assert func.code == "switch_1"
        assert func.name == "Power Switch"
        assert func.type == "bool"
        assert func.values == {"on": True, "off": False}
        assert func.description == "Controls power state"

    def test_device_function_defaults(self):
        func = DeviceFunction(code="brightness", name="Brightness", type="int")
        assert func.values is None
        assert func.description is None


class TestDeviceState:
    def test_device_state_creation(self):
        timestamp = datetime.now()
        state = DeviceState(
            device_id="device_001",
            timestamp=timestamp,
            status=DeviceStatus.ONLINE,
            properties={"power": "on", "brightness": 50},
        )
        assert state.device_id == "device_001"
        assert state.timestamp == timestamp
        assert state.status == DeviceStatus.ONLINE
        assert state.properties == {"power": "on", "brightness": 50}

    def test_device_state_get_property(self):
        state = DeviceState(
            device_id="device_001",
            timestamp=datetime.now(),
            status=DeviceStatus.ONLINE,
            properties={"power": "on", "brightness": 50},
        )
        assert state.get_property("power") == "on"
        assert state.get_property("brightness") == 50
        assert state.get_property("nonexistent") is None
        assert state.get_property("nonexistent", "default") == "default"

    def test_device_state_is_online(self):
        online_state = DeviceState(
            device_id="device_001",
            timestamp=datetime.now(),
            status=DeviceStatus.ONLINE,
            properties={},
        )
        assert online_state.is_online() is True

        offline_state = DeviceState(
            device_id="device_001",
            timestamp=datetime.now(),
            status=DeviceStatus.OFFLINE,
            properties={},
        )
        assert offline_state.is_online() is False


class TestTuyaDevice:
    def test_tuya_device_creation(self):
        device = TuyaDevice(
            device_id="device_001",
            name="Living Room Light",
            device_type=DeviceType.LIGHT,
            category="light",
        )
        assert device.device_id == "device_001"
        assert device.name == "Living Room Light"
        assert device.device_type == DeviceType.LIGHT
        assert device.category == "light"
        assert device.current_state is None

    def test_tuya_device_add_function(self):
        device = TuyaDevice(
            device_id="device_001",
            name="Living Room Light",
            device_type=DeviceType.LIGHT,
            category="light",
        )
        func = DeviceFunction(
            code="switch_1",
            name="Power Switch",
            type="bool",
        )
        device.add_function(func)
        assert len(device.functions) == 1
        assert device.functions[0] == func

    def test_tuya_device_get_function(self):
        device = TuyaDevice(
            device_id="device_001",
            name="Living Room Light",
            device_type=DeviceType.LIGHT,
            category="light",
        )
        func = DeviceFunction(
            code="switch_1",
            name="Power Switch",
            type="bool",
        )
        device.add_function(func)

        found_func = device.get_function("switch_1")
        assert found_func == func

        not_found = device.get_function("nonexistent")
        assert not_found is None

    def test_tuya_device_update_state(self):
        device = TuyaDevice(
            device_id="device_001",
            name="Living Room Light",
            device_type=DeviceType.LIGHT,
            category="light",
        )
        state = DeviceState(
            device_id="device_001",
            timestamp=datetime.now(),
            status=DeviceStatus.ONLINE,
            properties={"power": "on"},
        )
        device.update_state(state)
        assert device.current_state == state

    def test_tuya_device_to_dict(self):
        device = TuyaDevice(
            device_id="device_001",
            name="Living Room Light",
            device_type=DeviceType.LIGHT,
            category="light",
        )
        device_dict = device.dict()
        assert device_dict["device_id"] == "device_001"
        assert device_dict["name"] == "Living Room Light"
        assert device_dict["device_type"] == "light"


class TestDeviceCommand:
    def test_device_command_creation(self):
        command = DeviceCommand(
            device_id="device_001",
            function_code="switch_1",
            value="on",
        )
        assert command.device_id == "device_001"
        assert command.function_code == "switch_1"
        assert command.value == "on"
        assert command.timestamp is not None

    def test_device_command_with_timestamp(self):
        timestamp = datetime.now()
        command = DeviceCommand(
            device_id="device_001",
            function_code="switch_1",
            value="on",
            timestamp=timestamp,
        )
        assert command.timestamp == timestamp
