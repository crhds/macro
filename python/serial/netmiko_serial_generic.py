from netmiko import ConnectHandler
from netmiko.base_connection import BaseConnection
from netmiko.ssh_dispatcher import CLASS_MAPPER, platforms


def register_serial(base_type: str, wake: str = "\r") -> str:
    serial_type = base_type if base_type.endswith("_serial") else f"{base_type}_serial"
    if serial_type in CLASS_MAPPER:
        return serial_type

    if base_type not in CLASS_MAPPER:
        raise ValueError(f"存在しないdevice_type: {base_type}")
    base_cls = CLASS_MAPPER[base_type]

    def establish_connection(self, *args, **kwargs):
        return BaseConnection.establish_connection(self, *args, **kwargs)

    def session_preparation(self, *args, **kwargs):
        self.write_channel(wake)
        return base_cls.session_preparation(self, *args, **kwargs)

    serial_cls = type(
        f"{base_cls.__name__}Serial",
        (base_cls,),
        {
            "establish_connection": establish_connection,
            "session_preparation": session_preparation,
        },
    )

    CLASS_MAPPER[serial_type] = serial_cls
    if serial_type not in platforms:
        platforms.append(serial_type)
    return serial_type


def connect_serial(**kwargs):
    """device_type に SSH 用の名前(cisco_ios, fortinet など)を指定して使う。"""
    base_type = kwargs.pop("device_type")
    kwargs["device_type"] = register_serial(base_type)
    return ConnectHandler(**kwargs)