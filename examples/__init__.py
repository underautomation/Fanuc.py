"""
Helper for Fanuc.py examples
- Automatic sys.path setup
- Persistent robot configuration management
- License management
"""
from enum import Enum
import sys
import json
from pathlib import Path

# ==============================================================================
# Path setup for imports
# ==============================================================================
def setup_path():
    root = Path(__file__).parent.parent
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))

setup_path()

# ==============================================================================
# Configuration file management
# ==============================================================================
_config_file = Path(__file__).parent / "robot_config.json"

def _load_config():
    """Load saved configuration from file."""
    if _config_file.exists():
        try:
            with open(_config_file, 'r') as f:
                return json.load(f)
        except:
            pass
    return {}

def _save_config(config):
    """Save configuration to file."""
    with open(_config_file, 'w') as f:
        json.dump(config, f, indent=2)

def _get_setting(key, prompt, default=None, hide_default=False):
    """
    Generic helper to get a setting from the user.
    If already saved, proposes it as default. Otherwise, asks the user and saves it.
    
    Args:
        key: Config key to load/save
        prompt: Display prompt for the user
        default: Default value if none saved
        hide_default: If True, shows '****' instead of the saved value (for passwords)
    
    Returns:
        str: The setting value
    """
    config = _load_config()
    saved = config.get(key, default)

    if saved is not None:
        display = "****" if hide_default and saved else saved
        user_input = input(f"{prompt} [{display}]: ").strip()
        value = user_input if user_input else saved
    else:
        value = input(f"{prompt}: ").strip()

    # Save if value has changed or is new
    if value != config.get(key):
        config[key] = value
        _save_config(config)

    return value

# ==============================================================================
# Robot IP / Connection
# ==============================================================================
def get_robot_ip():
    """
    Gets the robot IP address or RoboGuide path.
    If already saved, proposes it as default.
    
    For a real robot, enter the IP address (e.g. 192.168.1.10).
    For RoboGuide on local machine, enter the workcell path (e.g. C:\\Users\\...\\Robot_1).
    For RoboGuide on remote machine, use UNC path (e.g. \\\\192.168.8.129\\Users\\...\\Robot_1).
    
    Returns:
        str: Robot IP address or RoboGuide path
    """
    return _get_setting("robot_ip", "Robot IP address or RoboGuide path")

# ==============================================================================
# Telnet settings
# ==============================================================================
def get_telnet_password():
    """
    Gets the telnet KCL password.
    Default Fanuc password is usually empty or 'ADMIN'.
    
    Returns:
        str: Telnet password
    """
    return _get_setting("telnet_password", "Telnet KCL password", default="")

# ==============================================================================
# FTP and SFTP settings
# ==============================================================================
def get_use_sftp():
    """
    Asks whether the files are transferred with SFTP instead of FTP.
    SFTP needs an R-50iA controller with the option SFTP Server (S612).
    Default is FTP.

    Returns:
        bool: True for SFTP, False for FTP
    """
    answer = _get_setting("use_sftp", "Use SFTP instead of FTP (y/n)", default="n")
    return answer.lower() in ("y", "yes")

def get_ftp_user(use_sftp=False):
    """
    Gets the FTP username, or the SFTP username when use_sftp is True.
    Default Fanuc FTP user is usually empty.
    SFTP is not anonymous: it needs a user account of the controller.
    The two logins are saved separately, both go to params.ftp.ftp_user.

    Args:
        use_sftp: True to ask the SFTP login instead of the FTP login

    Returns:
        str: Username
    """
    if use_sftp:
        return _get_setting("sftp_user", "SFTP username (user account of the controller)")
    return _get_setting("ftp_user", "FTP username", default="")

def get_ftp_password(use_sftp=False):
    """
    Gets the FTP password, or the SFTP password when use_sftp is True.
    Default Fanuc FTP password is usually empty.

    Args:
        use_sftp: True to ask the SFTP password instead of the FTP password

    Returns:
        str: Password
    """
    if use_sftp:
        return _get_setting("sftp_password", "SFTP password", hide_default=True)
    return _get_setting("ftp_password", "FTP password", default="")

def get_sftp_host_key_fingerprint():
    """
    Gets the expected fingerprint of the SFTP host key of the controller ("SHA256:...").
    With a fingerprint, the connection is refused when the controller presents another key.
    Enter '-' to accept any host key.
    The example ftp/ftp_sftp_host_key_fingerprint.py reads the fingerprint of a controller.

    Returns:
        str: Fingerprint, or None to accept any host key
    """
    value = _get_setting("sftp_host_key_fingerprint", "Expected SFTP host key fingerprint ('-' to accept any key)", default="-")
    return None if value == "-" else value

def save_sftp_host_key_fingerprint(fingerprint):
    """
    Saves the fingerprint that get_sftp_host_key_fingerprint() proposes by default.

    Args:
        fingerprint: Fingerprint of the host key ("SHA256:..."), or None to accept any host key
    """
    config = _load_config()
    config["sftp_host_key_fingerprint"] = fingerprint if fingerprint else "-"
    _save_config(config)

# ==============================================================================
# CGTP settings
# ==============================================================================
def get_cgtp_login():
    """
    Gets the CGTP Web Server login.
    Default is usually empty.
    
    Returns:
        str: CGTP login
    """
    return _get_setting("cgtp_login", "CGTP login", default="")

def get_cgtp_password():
    """
    Gets the CGTP Web Server password.
    Default is usually empty.
    
    Returns:
        str: CGTP password
    """
    return _get_setting("cgtp_password", "CGTP password", default="")

# ==============================================================================
# Stream Motion settings
# ==============================================================================
def get_stream_motion_version():
    """
    Gets the Stream Motion protocol version (1, 2 or 3).
    It must not be higher than the system variable $STMO.$USABLE_VER of the robot.
    Version 1 works on all controllers.

    Returns:
        int: Protocol version
    """
    return int(_get_setting("stream_motion_version", "Stream Motion protocol version (1, 2 or 3)", default="1"))

# ==============================================================================
# Language setting
# ==============================================================================
def get_language():
    """
    Gets the controller language.
    Supported languages: English, Japanese, Chinese.
    Default is English.
    
    Returns:
        str: Language name
    """
    return _get_setting("language", "Controller language (English/Japanese/Chinese)", default="English")

# ==============================================================================
# License management
# ==============================================================================
def setup_license():
    """
    Checks the current license state and handles registration.
    
    - If already licensed or in trial: prints license info
    - If expired or invalid: asks user for licensee/key and registers
    - If user has no key: shows URL to request a free trial
    
    Returns:
        LicenseInfo: The current license information
    """
    from underautomation.fanuc.fanuc_robot import FanucRobot
    from underautomation.fanuc.license.license_state import LicenseState

    # Try loading saved license credentials
    config = _load_config()
    saved_licensee = config.get("licensee", "")
    saved_key = config.get("license_key", "")

    # Register saved license if available
    if saved_licensee and saved_key:
        license_info = FanucRobot.register_license(saved_licensee, saved_key)
    else:
        # Create a temporary robot to check the default license state
        robot = FanucRobot()
        license_info = robot.license_info

    state = license_info.state

    # If license is valid (Licensed, Trial, or ExtraTrial), just display info
    if state == LicenseState.Licensed or state == LicenseState.Trial or state == LicenseState.ExtraTrial:
        print("=" * 60)
        print("LICENSE INFO")
        print("=" * 60)
        print(license_info)
        print("=" * 60)
        return license_info

    # License is invalid, expired, or needs maintenance
    print("=" * 60)
    print("LICENSE REGISTRATION REQUIRED")
    print("=" * 60)
    print(f"Current license state: {license_info}")
    print()
    print("If you don't have a license key, you can request a free")
    print("trial license immediately by email from:")
    print("  https://underautomation.com/license")
    print()

    licensee = input("Enter licensee (company/name) [leave empty to skip]: ").strip()
    if not licensee:
        print("Skipping license registration. Running in current mode.")
        return license_info

    key = input("Enter license key: ").strip()
    if not key:
        print("No key provided. Skipping registration.")
        return license_info

    # Register the license
    license_info = FanucRobot.register_license(licensee, key)

    # Save credentials
    config["licensee"] = licensee
    config["license_key"] = key
    _save_config(config)

    print()
    print("LICENSE REGISTERED:")
    print(license_info)
    print("=" * 60)

    return license_info

# ==============================================================================
# Helper: Connect to robot with selected protocols
# ==============================================================================
def connect_robot(enable_telnet=False, enable_ftp=False, enable_snpx=False, enable_cgtp=False, enable_stream_motion=False, use_sftp=None):
    """
    Creates a FanucRobot, sets up license, asks for connection settings,
    and connects with the specified protocols enabled.
    
    Args:
        enable_telnet: Enable Telnet/KCL protocol
        enable_ftp: Enable FTP protocol (robot.ftp), over FTP or SFTP
        enable_snpx: Enable SNPX protocol
        enable_cgtp: Enable CGTP Web Server protocol
        enable_stream_motion: Enable Stream Motion (J519 option)
        use_sftp: True for SFTP, False for FTP, None to ask the user. Only used with enable_ftp
    
    Returns:
        FanucRobot: Connected robot instance
    """
    from underautomation.fanuc.fanuc_robot import FanucRobot
    from underautomation.fanuc.connection_parameters import ConnectionParameters
    from underautomation.fanuc.common.languages import Languages

    # Setup license first
    setup_license()

    # Get robot address
    robot_ip = get_robot_ip()

    # Create robot and connection parameters
    robot = FanucRobot()
    params = ConnectionParameters(robot_ip)

    # Configure protocols
    params.telnet.enable = enable_telnet
    params.ftp.enable = enable_ftp
    params.snpx.enable = enable_snpx
    params.cgtp.enable = enable_cgtp

    # Set controller language
    language_name = get_language()
    language_map = {"english": Languages.English, "japanese": Languages.Japanese, "chinese": Languages.Chinese}
    params.language = language_map.get(language_name.lower(), Languages.English)

    # Disable unused protocols
    params.rmi.enable = False
    params.stream_motion.enable = enable_stream_motion

    # Set credentials if protocols are enabled
    if enable_telnet:
        password = get_telnet_password()
        params.telnet.telnet_kcl_password = password

    if enable_ftp:
        # FTP or SFTP: robot.ftp and its methods are the same, only this flag changes
        if use_sftp is None:
            use_sftp = get_use_sftp()
        params.ftp.use_sftp = use_sftp

        # Same properties for the FTP login and for the SFTP login
        user = get_ftp_user(use_sftp)
        pwd = get_ftp_password(use_sftp)
        params.ftp.ftp_user = user
        params.ftp.ftp_password = pwd

        if use_sftp:
            fingerprint = get_sftp_host_key_fingerprint()
            if fingerprint:
                params.ftp.sftp_host_key_fingerprint = fingerprint

    if enable_stream_motion:
        params.stream_motion.protocol_version = get_stream_motion_version()

    if enable_cgtp:
        login = get_cgtp_login()
        pwd = get_cgtp_password()
        params.cgtp.login = login
        params.cgtp.password = pwd

    # Connect
    protocols = []
    if enable_telnet: protocols.append("Telnet")
    if enable_ftp: protocols.append("SFTP" if use_sftp else "FTP")
    if enable_snpx: protocols.append("SNPX")
    if enable_cgtp: protocols.append("CGTP")
    if enable_stream_motion: protocols.append("Stream Motion")
    print(f"\nConnecting to {robot_ip} ({', '.join(protocols)})...")

    try:
        robot.connect(params)
    except Exception as e:
        error_msg = str(e)
        if "license" in error_msg.lower() or "trial" in error_msg.lower() or "expired" in error_msg.lower() or "InvalidLicenseException" in type(e).__name__:
            # Extract just the human-readable part (before .NET stack trace)
            readable = error_msg.split("\n")[0].strip() if "\n" in error_msg else error_msg
            # Safely print (some .NET exceptions contain Unicode chars that fail on Windows console)
            safe_msg = readable.encode("ascii", errors="replace").decode("ascii")
            print(f"\nLicense error: {safe_msg}")
            print("\nPlease register a valid license first.")
            print("Get a free trial at: https://underautomation.com/license")
            raise SystemExit(1)
        readable = error_msg.split("\n")[0].strip()
        if enable_ftp and use_sftp and "SFTP" in readable:
            # Refused login, other host key, no SFTP server...: the first line is the message of the SDK,
            # the rest is the .NET stack trace
            safe_msg = readable.encode("ascii", errors="replace").decode("ascii")
            print(f"\nConnection failed: {safe_msg}")
            print("\nRun the example again to change the SFTP user, the password or the expected")
            print("fingerprint of the host key ('-' accepts any key).")
            raise SystemExit(1)
        raise

    print("Connected successfully!")
    if enable_ftp and use_sftp:
        print(f"SFTP host key of the controller: {robot.ftp.host_key_fingerprint}")
    print()

    return robot
