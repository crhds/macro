import csv
import logging
from datetime import datetime
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from netmiko import ConnectHandler

LOG_DIR = Path("network_logs")
CMD_DIR = Path("commands")    
DEVICES_FILE = "devices.csv"
MAX_CONCURRENT = 20

LOG_DIR.mkdir(exist_ok=True)
CMD_DIR.mkdir(exist_ok=True) 

def load_devices(file_path):
    if not Path(file_path).exists():
        return []
    with open(file_path, mode="r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def worker_task(device):
    hostname = device.get("host_name", "unknown")
    ip = device.get("ip")
    cmd_file_name = device.get("commands", "").strip()
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    session_log_path = LOG_DIR / f"{hostname}_{ip}_{timestamp}_session.log"

    target_commands = []
    if cmd_file_name:
        cmd_path = CMD_DIR / cmd_file_name
        if cmd_path.exists():
            target_commands = [line.strip() for line in cmd_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        else:
            return f"{hostname}: Error (Command file '{cmd_file_name}' not found)"
    else:
        return f"{hostname}: Skip (No command file specified)"

    connection_params = {
        "device_type": device["device_type"],
        "host": ip,
        "username": device["username"],
        "password": device["password"],
        "secret": device.get("password"),
        "session_log": str(session_log_path),
        "conn_timeout": 20,
    }

    print(f"[Start] {hostname} ({ip}) - Using {cmd_file_name}")

    try:
        with ConnectHandler(**connection_params) as net_connect:
            net_connect.enable()
            
            for cmd in target_commands:
                net_connect.send_command(cmd)
            
            return f"{hostname}: Success"

    except Exception as e:
        return f"{hostname}: Fail ({type(e).__name__})"

def main():
    devices = load_devices(DEVICES_FILE)
    if not devices:
        print("No devices to process.")
        return

    print(f"Executing tasks for {len(devices)} devices...")
    
    with ThreadPoolExecutor(max_workers=MAX_CONCURRENT) as executor:
        results = list(executor.map(worker_task, devices))

    print("\n--- Summary ---")
    for res in results:
        print(res)

if __name__ == "__main__":
    main()