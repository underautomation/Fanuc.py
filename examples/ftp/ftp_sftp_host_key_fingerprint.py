"""
SFTP - Host Key Fingerprint
============================
Read the fingerprint of the SFTP host key of the controller, then connect again with
this fingerprint: the connection is refused when the controller presents another key.
SFTP needs an R-50iA controller with the option SFTP Server (S612).
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from examples import setup_license, get_robot_ip, get_ftp_user, get_ftp_password, save_sftp_host_key_fingerprint
from underautomation.fanuc.fanuc_robot import FanucRobot
from underautomation.fanuc.connection_parameters import ConnectionParameters

print("=" * 60)
print("  FANUC SDK - SFTP: Host Key Fingerprint")
print("=" * 60)

setup_license()

robot_ip = get_robot_ip()
user = get_ftp_user(use_sftp=True)
password = get_ftp_password(use_sftp=True)


def connect_sftp(expected_fingerprint=None):
    """Connect with SFTP only. With a fingerprint, the host key of the controller must match it."""
    params = ConnectionParameters(robot_ip)
    params.cgtp.enable = False  # enabled by default, not needed here

    params.ftp.enable = True
    params.ftp.use_sftp = True
    params.ftp.ftp_user = user          # with SFTP: a user account of the controller
    params.ftp.ftp_password = password
    if expected_fingerprint:
        params.ftp.sftp_host_key_fingerprint = expected_fingerprint

    robot = FanucRobot()
    robot.connect(params)
    return robot


# 1. Without a fingerprint, the link is encrypted but any host key is accepted
print("\n1. Connection without a fingerprint")
robot = connect_sftp()
fingerprint = robot.ftp.host_key_fingerprint
robot.disconnect()
print(f"   Host key of the controller: {fingerprint}")

# 2. With the fingerprint read above, the same controller is accepted
print("\n2. Connection with this fingerprint")
robot = connect_sftp(fingerprint)
robot.disconnect()
print("   Accepted: the controller presented the same key.")

# 3. With another fingerprint, the connection must be refused
print("\n3. Connection with another fingerprint")
other_fingerprint = "SHA256:" + "A" * 43
try:
    robot = connect_sftp(other_fingerprint)
    robot.disconnect()
    print("   Accepted. This is not expected: report it at https://underautomation.com/contact")
except Exception as e:
    # First line of the message of the SDK, without the .NET stack trace
    message = str(e).split("\n")[0].strip()
    print(f"   Refused: {message}")

# Keep the fingerprint in your own configuration: the other FTP examples can use it
answer = input("\nUse this fingerprint in the other examples (y/n) [n]: ").strip().lower()
if answer in ("y", "yes"):
    save_sftp_host_key_fingerprint(fingerprint)
    print("Saved in examples/robot_config.json.")
