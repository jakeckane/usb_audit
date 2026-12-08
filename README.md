# USB Audit — Windows USB History Collector

A lightweight, zero-dependency Python tool that extracts historical USB device artifacts from the Windows Registry and exports a clean, plain-text forensic report (`usb_history.txt`).

Designed for digital forensics, incident response (DFIR), and cybersecurity coursework, this script operates in strictly **read-only** mode without modifying system state or requiring third-party libraries.

---

## Features

* **Zero External Dependencies:** Built exclusively with the Python standard library (`ctypes`, `sys`, `winreg`).
* **Read-Only Forensic Collection:** Queries `HKLM\SYSTEM\CurrentControlSet\Enum\USB` and `USBSTOR` without altering Registry keys or system settings.
* **No Elevation Required:** Runs under standard Windows user accounts (displays a notice if executed without Administrator privileges).
* **Noise Filtering:** Automatically excludes built-in motherboard `ROOT_HUB` USB controllers.
* **Structured ID Parsing:** Breaks down Windows Device Instance IDs into Vendor ID (VID), Product ID (PID), multi-interface tags (`MI_`), and serial numbers.
* **Pseudo-Serial Detection:** Identifies when Windows has generated a synthetic instance ID instead of reading a factory hardware serial number.
* **Plain-Text Reporting:** Exports all discovered devices to `usb_history.txt` with each device's `FriendlyName` (defaulting to `N/A` if not recorded).

---

## Requirements

* **Operating System:** Windows (Windows 10 / 11 or Windows Server)
* **Python:** Python 3.6 or higher
* **Dependencies:** None

---

## Installation & Usage

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/jakeckane/usb_audit.git](https://github.com/jakeckane/usb_audit.git)
   cd usb_audit
   ```

2. **Run the script** from Command Prompt or PowerShell:
   ```bash
   python usb_collector.py
   ```

3. **View the report:**
   Once complete, the script prints the total number of devices found and creates `usb_history.txt` in the same directory.

---

## How It Works

1. **Environment Verification:** Confirms the script is running on Windows (`sys.platform == 'win32'`) and checks whether the terminal has Administrator privileges.
2. **Registry Traversal:** Walks two Registry hives under `HKEY_LOCAL_MACHINE`:
   * `SYSTEM\CurrentControlSet\Enum\USB` (general USB peripherals, hubs, and composite devices)
   * `SYSTEM\CurrentControlSet\Enum\USBSTOR` (USB mass storage devices such as flash drives and external disks)
3. **Artifact Extraction:** For each non-`ROOT_HUB` hardware folder and serial/instance subkey, the script reconstructs the full Device Instance ID, parses its components, and reads the `FriendlyName` string value.
4. **Report Export:** Iterates over the collected device records and writes each key-value pair into `usb_history.txt`.

---

## Example Output

```text
2 USB Devices Found

device_instance_id: USB\VID_0781&PID_5581\4C530001231120118293
enumerator: USB
vid: 0781
pid: 5581
interface_tag: 
instance_id: 4C530001231120118293
serial_number: 4C530001231120118293
is_pseudo_serial: False
friendly_name: SanDisk Ultra

device_instance_id: USB\VID_03F0&PID_089D&MI_00\6&2afd919&0&0000
enumerator: USB
vid: 03F0
pid: 089D
interface_tag: 00
instance_id: 6&2afd919&0&0000
serial_number: 6&2afd919&0&0000
is_pseudo_serial: True
friendly_name: N/A
```

---

## Output Field Reference

| Field | Description |
| :--- | :--- |
| `device_instance_id` | Full Registry identifier combining enumerator, hardware ID, and instance ID (`Enumerator\HardwareID\InstanceID`). |
| `enumerator` | Windows bus or driver category (`USB` for general USB devices, `USBSTOR` for USB storage). |
| `vid` | 4-character hexadecimal **Vendor ID** identifying the hardware manufacturer. |
| `pid` | 4-character hexadecimal **Product ID** identifying the specific device model. |
| `interface_tag` | Multi-interface index (e.g., `00` from `MI_00`) present on composite devices exposing multiple functions. Blank if not applicable. |
| `instance_id` | Unique subkey identifier assigned to a specific device connection or interface. |
| `serial_number` | Factory hardware serial number when available, or the raw instance string if no hardware serial exists. |
| `is_pseudo_serial` | `True` if the second character of `instance_id` is `&` (indicating a Windows-generated pseudo-serial); `False` for hardware serial numbers. |
| `friendly_name` | Human-readable device name pulled from the Registry `FriendlyName` value, or `N/A` if not present. |

---

## Scope & Limitations

* **Registry Snapshot Only:** This tool captures historical USB presence recorded in the Windows Registry. It does not parse Windows Event Logs, SetupAPI logs, or first/last connection timestamps.
* **No Live Device Polling:** Does not query WMI or track currently mounted drive letters.
* **Authorized Use:** Intended for educational purposes and authorized digital forensics or system auditing.

---

## License

This project is open source and available under the [MIT License](LICENSE).
