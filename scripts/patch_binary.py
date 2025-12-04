#!/usr/bin/env python3
import os
import sys
import shutil
import subprocess
from pathlib import Path

def run_command(cmd, check=True):
    """Runs a shell command."""
    print(f"Running: {' '.join(cmd)}")
    subprocess.run(cmd, check=check)

def patch_binary(binary_path):
    """Patches the binary to allow setcap usage."""
    binary = Path(binary_path).resolve()
    if not binary.exists():
        print(f"Error: Binary not found at {binary}")
        sys.exit(1)

    print(f"Processing binary: {binary}")

    # Check for required tools
    if not shutil.which("patchelf"):
        print("Error: patchelf is not installed.")
        sys.exit(1)
    if not shutil.which("setcap"):
        print("Error: setcap is not installed.")
        sys.exit(1)

    # 1. Patch RPATH/NEEDED if necessary
    # We assume we need to fix the $ORIGIN issue for relocatable python builds
    # Strategy: Replace $ORIGIN in DT_NEEDED with the actual library name, 
    # relying on RUNPATH/RPATH which we will ensure is absolute.
    
    # Get the library directory (assuming standard python layout: bin/python -> lib/...)
    # For uv python: .../bin/python3.13 -> .../lib/libpython3.13.so.1.0
    # The lib dir is usually ../lib relative to bin
    lib_dir = binary.parent.parent / "lib"
    if not lib_dir.exists():
        print(f"Warning: Could not infer lib dir at {lib_dir}")
    else:
        print(f"Inferred lib dir: {lib_dir}")

    # Create a temp copy to patch
    temp_binary = binary.with_suffix(".tmp")
    shutil.copy(binary, temp_binary)

    try:
        # Set RPATH to absolute path of lib_dir
        if lib_dir.exists():
            run_command(["patchelf", "--set-rpath", str(lib_dir), str(temp_binary)])

        # Replace $ORIGIN based dependency if it exists
        # We try to replace the specific python lib dependency
        # First, find the needed libraries
        result = subprocess.run(["patchelf", "--print-needed", str(temp_binary)], capture_output=True, text=True)
        needed_libs = result.stdout.splitlines()
        
        for lib in needed_libs:
            if "$ORIGIN" in lib:
                # Extract the simple name (e.g., libpython3.13.so.1.0)
                simple_name = os.path.basename(lib)
                print(f"Patching needed library: {lib} -> {simple_name}")
                run_command(["patchelf", "--replace-needed", lib, simple_name, str(temp_binary)])

        # Move back
        shutil.move(temp_binary, binary)
        
        # Make executable (shutil.copy might lose permissions or ownership issues?)
        binary.chmod(0o755)

    except Exception as e:
        print(f"Error during patching: {e}")
        if temp_binary.exists():
            temp_binary.unlink()
        sys.exit(1)

    # 2. Apply Capabilities
    print("Applying capabilities...")
    try:
        run_command(["sudo", "setcap", "cap_net_raw+ep", str(binary)])
        print("Successfully applied cap_net_raw+ep")
    except subprocess.CalledProcessError:
        print("Error: Failed to set capabilities. Do you have sudo access?")
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <path_to_python_binary_or_executable>")
        sys.exit(1)
    
    patch_binary(sys.argv[1])
