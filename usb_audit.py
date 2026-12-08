import ctypes
import sys
import winreg

# Check that os is windows

def windows_check():
    return sys.platform == 'win32'

# Check that admin privileges are enabled via boolean. 1 = true, 0 = false

def admin_check():
    if not windows_check():
        return False
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except (AttributeError, OSError): # AE -> checks feature exists, OSE -> checks that feature executes properly
        return False

def parse_win_instance_id(device_id):
    enumerator = ""
    vid = ""
    pid = ""
    interface_tag = ""
    instance_id = ""
    serial_number = ""
    is_pseudo_serial = False

    parts = device_id.split("\\")
    if len(parts) == 3:
        enumerator = parts[0].upper()
        vid_pid = parts[1]
        instance_id = parts[2]

        # Cuts vid_pid string into separate pid, vid, accounting for possible interface tag
        vid_pid_split = vid_pid.split("&")
        for part in vid_pid_split:
            part_upper = part.upper()
            if part_upper.startswith("VID_"):
                vid = part_upper.replace("VID_", "")
            elif part_upper.startswith("PID_"):
                pid = part_upper.replace("PID_", "")
            elif part_upper.startswith("MI_"):
                interface_tag = part_upper.replace("MI_", "")

        # Checks if serial number is real or fake
        # Checks that the instance ID isn't empty or a single character
        # If second character in string is '&', it is a pseudo serial number
        # If true, makes is_pseudo_serial true and does not split the instance id
        if len(instance_id) >= 2 and instance_id[1] == "&":
            is_pseudo_serial = True
            serial_number = instance_id
        else:
            serial_number = instance_id.split("&")[0]

    return {
        "device_instance_id": device_id,
        "enumerator": enumerator,
        "vid": vid,
        "pid": pid,
        "interface_tag": interface_tag,
        "instance_id": instance_id,
        "serial_number": serial_number,
        "is_pseudo_serial": is_pseudo_serial,
    }

# Collect Retroactive USB Data from Registry
# Gather enumerator \USB, Subkey1 (Hardware ID) and Subkey2 (Instance ID)

# Finds which hardware and serial folders exist
def get_subkeys(path):
    subkeys = []
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
            count = winreg.QueryInfoKey(key)[0]
            for i in range(count):
                name = winreg.EnumKey(key, i)
                subkeys.append(name)
    except OSError:
        return []
    return subkeys

# Pulls FriendlyName from found folders
def get_value(path, value_name):
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, path) as key:
            value, _ = winreg.QueryValueEx(key, value_name)
            return str(value)
    except OSError:
        return ""


# Opens USB and USBSTOR
# Loops through every Hardware folder, skips ROOT_HUB folders (motherboard USB Controller)
# Grabs the serial number inside each hardware folder
# Looks for a friendly name
# Creates a device ID and sends it to parse_win_instance_id

def collect_registry_usb_devices():
    if not windows_check():
        return []

    devices = []

    for enumerator in ("USB", "USBSTOR"):
        enum_path = f"SYSTEM\\CurrentControlSet\\Enum\\{enumerator}"

        for hardware_folder in get_subkeys(enum_path):
            if hardware_folder.upper().startswith("ROOT_HUB"): # Skips built-in motherboard usb controller
                continue

            hardware_file_path = f"{enum_path}\\{hardware_folder}" #SYSTEM\CurrentControlSet\Enum\USB\VID_03F0&PID_089

            for serial_folder in get_subkeys(hardware_file_path):
                device_path = f"{hardware_file_path}\\{serial_folder}" #SYSTEM\CurrentControlSet\Enum\USB\VID_03F0&PID_089D\000000000000

                name = get_value(device_path, "FriendlyName") or "N/A" #Opens file and scrapes FriendlyName

                device_id = f"{enumerator}\\{hardware_folder}\\{serial_folder}" #Combines enum, vid pid, serial number
                usb_device_record = parse_win_instance_id(device_id)
                usb_device_record["friendly_name"] = name

                devices.append(usb_device_record)

    return devices

def export_usb_audit(devices, filename="usb_history.txt"):
    with open(filename, "w", encoding="utf-8") as audit_report:
        audit_report.write(f"{len(devices)} USB Devices Found\n\n")

        for device in devices:
            for key, value in device.items():
                audit_report.write(f"{key}: {value}\n")
            audit_report.write("\n")


def main():
    if not windows_check():
        print("Error: This script only runs on Windows.")
        sys.exit(1)

    if not admin_check():
        print("Note: Running without Administrator privileges.")

    devices = collect_registry_usb_devices()
    export_usb_audit(devices)
    print(f"Done! Saved {len(devices)} devices to usb_history.txt")


if __name__ == "__main__":
    main()