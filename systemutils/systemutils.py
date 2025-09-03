import subprocess
import json
import datetime
import os
import platform
import logging
import uuid
import shutil
import re
import requests

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# File to store the unique machine ID
ID_FILE = "machine_id.txt"

def get_machine_id():
    """Generates a unique machine ID and stores it in a file."""
    if os.path.exists(ID_FILE):
        with open(ID_FILE, 'r') as f:
            machine_id = f.read().strip()
            if machine_id:
                return machine_id
    
    new_id = str(uuid.uuid4())
    with open(ID_FILE, 'w') as f:
        f.write(new_id)
    logging.info(f"Generated new unique machine ID: {new_id}")
    return new_id

def run_powershell_command(command):
    """Executes a PowerShell command on Windows and returns the output."""
    try:
        logging.info(f"  -> Running PowerShell command: {command}")
        result = subprocess.run(
            ['powershell.exe', '-Command', command],
            capture_output=True,
            text=True
        )
        return result.stdout.strip()
    except Exception as e:
        logging.error(f"  -> Error running command: {e}")
        return None

def run_linux_command(command):
    """Executes a Linux command and returns the output."""
    try:
        # Check if the command exists
        command_path = shutil.which(command.split()[0])
        if not command_path:
            logging.warning(f"  -> Command not found: {command.split()[0]}")
            return None

        logging.info(f"  -> Running Linux command: {command}")
        result = subprocess.run(
            command.split(),
            capture_output=True,
            text=True
        )
        return result.stdout.strip()
    except Exception as e:
        logging.error(f"  -> Error running command: {e}")
        return None

def run_macos_command(command):
    """Executes a macOS command and returns the output."""
    try:
        logging.info(f"  -> Running macOS command: {command}")
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            shell=True
        )
        return result.stdout.strip()
    except Exception as e:
        logging.error(f"  -> Error running command: {e}")
        return None

def get_windows_health_data():
    """Gathers all system health data for a Windows OS."""
    logging.info("Gathering health data for Windows...")
    data = {}
    
    output = run_powershell_command("manage-bde -status C:")
    data['disk_encrypted'] = "Encryption Method:" in output and "Protection Status: On" in output if output else False
    logging.info(f"  -> Disk encryption status: {'On' if data['disk_encrypted'] else 'Off'}")

    output = run_powershell_command("Get-WindowsUpdate -IsInstallable -AutoSelect -MicrosoftUpdate -Verbose")
    data['os_up_to_date'] = "KB" not in output if output else False
    logging.info(f"  -> OS update status: {'Up to date' if data['os_up_to_date'] else 'Pending'}")

    output = run_powershell_command("Get-MpComputerStatus")
    data['antivirus_active'] = "AntivirusEnabled : True" in output if output else False
    logging.info(f"  -> Antivirus status: {'Active' if data['antivirus_active'] else 'Inactive'}")
    
    is_ok, status_message = get_windows_sleep_settings()
    data['inactivity_sleep_ok'] = is_ok
    logging.info(f"  -> Sleep settings status: {'OK' if is_ok else 'Not OK'}. Timeout: {status_message}")
    
    return data

def get_windows_sleep_settings():
    """Checks if inactivity sleep is set to <= 10 minutes on Windows."""
    try:
        scheme_output = run_powershell_command("powercfg /getactivescheme")
        scheme_guid_match = re.search(r'\((.*?)\)\s+([a-f0-9-]+)', scheme_output, re.I)
        if not scheme_guid_match:
            return False, "Could not retrieve power scheme"
        scheme_guid = scheme_guid_match.group(2)
        
        timeout_output = run_powershell_command(f"powercfg /q {scheme_guid} SUB_SLEEP HIBERNATEIDLE")
        
        seconds_pattern = r'Current AC Power Setting Index: 0x([0-9a-f]+)'
        match = re.search(seconds_pattern, timeout_output, re.I)
        
        if match:
            timeout_seconds = int(match.group(1), 16)
            timeout_minutes = timeout_seconds // 60
            
            if timeout_seconds <= 600:
                return True, f"{timeout_minutes} minutes"
            else:
                return False, f"{timeout_minutes} minutes"
    except Exception as e:
        logging.error(f"Error checking sleep settings: {e}")
        return False, "Error"
    return False, "Not Found"

def get_linux_health_data():
    """Gathers all system health data for a Linux OS."""
    logging.info("Gathering health data for Linux...")
    data = {}

    output = run_linux_command("lsblk -o NAME,MOUNTPOINT")
    data['disk_encrypted'] = 'crypt' in output if output else False
    logging.info(f"  -> Disk encryption status: {'On' if data['disk_encrypted'] else 'Off'}")

    output = run_linux_command("apt list --upgradable")
    data['os_up_to_date'] = "upgradable" not in output if output else False
    logging.info(f"  -> OS update status: {'Up to date' if data['os_up_to_date'] else 'Pending'}")

    # Antivirus Status (ClamAV)
    output = run_linux_command("clamdscan --version")
    data['antivirus_active'] = "ClamAV" in output if output else False
    logging.info(f"  -> Antivirus status: {'Active' if data['antivirus_active'] else 'Inactive'}")

    is_ok, status_message = get_linux_sleep_settings()
    data['inactivity_sleep_ok'] = is_ok
    logging.info(f"  -> Sleep settings status: {'OK' if is_ok else 'Not OK'}. Timeout: {status_message}")

    return data

def get_linux_sleep_settings():
    """Checks if inactivity sleep is set to <= 10 minutes on a GNOME desktop."""
    try:
        output = run_linux_command("gsettings get org.gnome.desktop.session idle-delay")
        if output:
            timeout_seconds = int(output.split()[1])
            timeout_minutes = timeout_seconds // 60
            
            if timeout_seconds <= 600:
                return True, f"{timeout_minutes} minutes"
            else:
                return False, f"{timeout_minutes} minutes"
    except Exception as e:
        logging.error(f"Error checking sleep settings: {e}")
        return False, "Error"
    return False, "Not Found"

def get_macos_health_data():
    """Gathers all system health data for a macOS."""
    logging.info("Gathering health data for macOS...")
    data = {}

    # Check FileVault (disk encryption) status
    output = run_macos_command("fdesetup status")
    data['disk_encrypted'] = "FileVault is On" in output if output else False
    logging.info(f"  -> Disk encryption status: {'On' if data['disk_encrypted'] else 'Off'}")

    # Check for available software updates
    output = run_macos_command("softwareupdate -l")
    data['os_up_to_date'] = "No new software available" in output if output else False
    logging.info(f"  -> OS update status: {'Up to date' if data['os_up_to_date'] else 'Pending'}")

    # Check XProtect (built-in antivirus) status
    xprotect_active = False
    try:
        # Check if XProtect is running
        output = run_macos_command("ps aux | grep -i xprotect")
        if output and "XProtectService" in output:
            xprotect_active = True
        
        # Also check system integrity protection
        output = run_macos_command("csrutil status")
        if output and "enabled" in output:
            xprotect_active = True
    except Exception as e:
        logging.error(f"Error checking antivirus: {e}")
    
    data['antivirus_active'] = xprotect_active
    logging.info(f"  -> Antivirus status: {'Active' if data['antivirus_active'] else 'Inactive'}")

    # Check sleep settings
    is_ok, status_message = get_macos_sleep_settings()
    data['inactivity_sleep_ok'] = is_ok
    logging.info(f"  -> Sleep settings status: {'OK' if is_ok else 'Not OK'}. Timeout: {status_message}")

    return data

def get_macos_sleep_settings():
    """Checks if inactivity sleep is set to <= 10 minutes on macOS."""
    try:
        # Get computer sleep timeout (in minutes)
        output = run_macos_command("pmset -g | grep sleep")
        if output:
            # Look for sleep timeout value
            match = re.search(r'sleep\s+(\d+)', output)
            if match:
                timeout_minutes = int(match.group(1))
                
                if timeout_minutes <= 10:
                    return True, f"{timeout_minutes} minutes"
                else:
                    return False, f"{timeout_minutes} minutes"
        
        # Alternative: check displaysleep
        output = run_macos_command("pmset -g | grep displaysleep")
        if output:
            match = re.search(r'displaysleep\s+(\d+)', output)
            if match:
                timeout_minutes = int(match.group(1))
                
                if timeout_minutes <= 10:
                    return True, f"{timeout_minutes} minutes (display)"
                else:
                    return False, f"{timeout_minutes} minutes (display)"
    except Exception as e:
        logging.error(f"Error checking sleep settings: {e}")
        return False, "Error"
    
    return False, "Not Found"

def get_system_health_data():
    """Gathers all system health data based on the current operating system."""
    os_name = platform.system()
    logging.info(f"Detected OS: {os_name}")
    
    if os_name == 'Windows':
        health_data = get_windows_health_data()
    elif os_name == 'Linux':
        health_data = get_linux_health_data()
    elif os_name == 'Darwin': # macOS
        health_data = get_macos_health_data()
    else:
        health_data = {}
        logging.warning("OS not recognized. Cannot perform checks.")

    health_data["machine_id"] = get_machine_id()
    health_data["timestamp"] = datetime.datetime.now().isoformat()
    health_data["os_info"] = os_name
    
    return health_data

