from netmiko_serial_generic import connect_serial

common = {
    "device_type": "cisco_ios",
    "secret": "password",
    "host": "localhost",
    "username": "example",
    "password": "example",
    "session_log": "output.log",
    "serial_settings": {"port": "COM3", "baudrate": 9600},
    "auth_timeout": 20,
}

with connect_serial(**common) as conn:
    conn.enable()
    print(conn.send_command("show running-config"))