"""
SFTP - Connect and List Files
==============================
Connect with SFTP instead of FTP and list a directory of the controller.
SFTP needs an R-50iA controller with the option SFTP Server (S612).
The calls on robot.ftp are the same as with FTP.
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from examples import connect_robot

print("=" * 60)
print("  FANUC SDK - SFTP: Connect and List Files")
print("=" * 60)

# Connect with SFTP: connect_robot() sets params.ftp.use_sftp = True.
# The login goes to params.ftp.ftp_user and params.ftp.ftp_password, like for FTP.
# With SFTP it is a user account of the controller, with a password.
robot = connect_robot(enable_ftp=True, use_sftp=True)

try:
    # robot.ftp is the same client as with FTP
    print(f"Connection uses SFTP: {robot.ftp.is_sftp}")

    # Give the device first ("md:/"): the SDK finds its folder on the SFTP server.
    # A path that starts with "/" is sent to the SFTP server as it is.
    while True:
        path = input("\nEnter directory to list [md:/], or 'q' to quit: ").strip()
        if path.lower() == 'q':
            break
        if not path:
            path = "md:/"

        try:
            items = robot.ftp.direct_file_handling.get_listing(path)
        except Exception as e:
            # The controller refused the request: show its answer and ask another path
            message = str(e).split("\n")[0].strip()
            print(f"  Cannot list {path}: {message}")
            continue

        print(f"\nListing: {path}")
        print("-" * 60)
        print(f"  {'#':>3}  {'Type':<5} {'Name':<30} {'Size':<15} {'Modified':<20}")
        print(f"  {'---':>3}  {'-----':<5} {'-----':<30} {'-----':<15} {'-----':<20}")

        for i, item in enumerate(items):
            type_str = "[DIR]" if str(item.type) == "Directory" else "     "
            size_str = f"{item.size} bytes" if item.size > 0 else ""
            modified_str = item.modified.strftime("%Y-%m-%d") if item.modified.year > 1 else ""
            print(f"  {i+1:3}. {type_str} {item.name:<30} {size_str:<15} {modified_str:<20}")

finally:
    robot.disconnect()
    print("Disconnected.")
