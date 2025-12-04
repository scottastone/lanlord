#!/usr/bin/env python3
import os
import sys
import subprocess
import shutil
from rich.console import Console
from pathlib import Path

def run_command(cmd, check=True):
    """Runs a shell command."""
    print(f"Running: {' '.join(cmd)}")
    subprocess.run(cmd, check=check)

def get_mac_vendors_path():
    """Finds the mac-vendor-lookup cache file."""
    # Default location is ~/.cache/mac-vendors.txt
    # But we should use the library to find/update it
    try:
        print("Updating MAC vendor database for build...")
        subprocess.run(
            ["uv", "run", "python", "-c", "from mac_vendor_lookup import MacLookup; MacLookup().update_vendors()"],
            check=True
        )
        # Get the path
        result = subprocess.run(
            ["uv", "run", "python", "-c", "from mac_vendor_lookup import MacLookup; print(MacLookup.cache_path)"],
            capture_output=True, text=True, check=True
        )
        path = result.stdout.strip()
        if os.path.exists(path):
            return path
        # Fallback to home dir expansion if it returned ~ path
        path = os.path.expanduser(path)
        if os.path.exists(path):
            return path
        return None
    except Exception as e:
        print(f"Error handling mac vendors: {e}")
        return None

def build():
    """Builds the standalone executable."""
    print("Starting build process...")

    # 1. Find/Update MAC vendor data
    mac_vendors_path = get_mac_vendors_path()
    if not mac_vendors_path:
        print("Error: Could not find 'mac-vendors.txt'.")
        sys.exit(1)
    print(f"Found MAC vendor database at: {mac_vendors_path}")

    # 2. Run PyInstaller
    # --add-data format: source:dest (linux uses :)
    add_data = f"{mac_vendors_path}:mac-vendors.txt"
    
    cmd = [
        "uv", "run", "pyinstaller",
        "--onefile",
        "--name", "lanlord",
        "--add-data", add_data,
        "--clean",
        "--log-level", "WARN",
        "lanlord/main.py"
    ]
    
    run_command(cmd)

    # 3. Apply Capabilities
    dist_path = Path("dist/lanlord").resolve()
    if not dist_path.exists():
        print("Error: Build failed, dist/lanlord not found.")
        sys.exit(1)

    print(f"Build successful: {dist_path}")
    print("Applying capabilities...")
    
    try:

        console = Console()
        console.print(
            "\n[bold yellow]Wait![/bold yellow] To capture packets without root privileges, "
            "we need to set the [bold green]cap_net_raw[/bold green] capability on the binary.\n"
            "This requires [bold red]sudo[/bold red] access. Please enter your password if prompted."
        )

        run_command(["sudo", "setcap", "cap_net_raw+ep", str(dist_path)])
        print("Successfully applied cap_net_raw+ep")
    except subprocess.CalledProcessError:
        print("Error: Failed to set capabilities. Do you have sudo access?")
        sys.exit(1)

    print("\nDone! You can run the tool with: ./dist/lanlord")

if __name__ == "__main__":
    build()
