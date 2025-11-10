import os
import time
import ctypes
import subprocess



# Set your inactivity threshold in seconds (e.g., 600 seconds = 10 minutes)
INACTIVITY_THRESHOLD = 3600  # Adjust this as desired

def get_idle_time():
    """Get the idle time in seconds for Windows."""
    class LASTINPUTINFO(ctypes.Structure):
        _fields_ = [("cbSize", ctypes.c_ulong), ("dwTime", ctypes.c_ulong)]

    lii = LASTINPUTINFO()
    lii.cbSize = ctypes.sizeof(LASTINPUTINFO)
    ctypes.windll.user32.GetLastInputInfo(ctypes.byref(lii))
    idle_time = (ctypes.windll.kernel32.GetTickCount() - lii.dwTime) / 1000.0
    return idle_time

def connect_tailscale():
    """Connect to Tailscale using Tailscale CLI."""
    os.system("tailscale up")  # Run the Tailscale CLI command to connect

def tailscale_active():
    machine_id = 'mmkmsannemo'
    subprocess_arguments = {'args':''}
    return 'mmkmsannemo' in subprocess.run('tailscale status --active', capture_output=True, text=True).stdout

def main():
    while True:
        if get_idle_time() > INACTIVITY_THRESHOLD and tailscale_active() == False:
            print("System inactive, connecting to Tailscale...")
            connect_tailscale()
            break
        elif tailscale_active():
            print("Tailscale already connected, exiting program...")
            break
        else:
            # Sleep to avoid constant CPU usage, then check again
            time.sleep(60 if INACTIVITY_THRESHOLD > 60 else INACTIVITY_THRESHOLD)

if __name__ == "__main__":
    main()
