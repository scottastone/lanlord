import sys
import argparse
from rich.console import Console
from lanlord import network_info, scanner, ui

console = Console()

def main():
    parser = argparse.ArgumentParser(description="Network Investigation Tool")
    parser.add_argument("--update-vendors", action="store_true", help="Update the MAC vendor database")
    args = parser.parse_args()

    if args.update_vendors:
        scanner.update_vendors_db()
        sys.exit(0)

    with console.status("[bold green]Gathering network information...") as status:
        try:
            net_info = network_info.get_local_interface_info()
            gateway = net_info['gateway']
            interface = net_info['interface']
            cidr = net_info['cidr']
            ip = net_info['ip']
        except Exception as e:
            console.print(f"[bold red]Error gathering network info:[/bold red] {e}")
            sys.exit(1)

    ui.print_network_summary(gateway, interface, cidr, ip)

    with console.status(f"[bold green]Scanning network {cidr} on {interface}...") as status:
        try:
            devices = scanner.scan_network(cidr, interface)
        except PermissionError:
            console.print("[bold red]Error:[/bold red] Permission denied. Please run with sudo.")
            sys.exit(1)
        except Exception as e:
            console.print(f"[bold red]Error scanning network:[/bold red] {e}")
            sys.exit(1)

    import concurrent.futures

    def resolve_device_details(device):
        """Resolves vendor, hostname, and ping status for a device."""
        device['vendor'] = scanner.get_mac_vendor(device['mac'])
        device['hostname'] = scanner.get_hostname(device['ip'], interface=interface)
        device['ping'] = scanner.ping_device(device['ip'], device['mac'], interface=interface)
        return device

    with console.status("[bold green]Resolving device details...") as status:
        with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
            # Submit all tasks
            futures = [executor.submit(resolve_device_details, device) for device in devices]
            # Wait for completion (optional, but ensures all are done before printing)
            concurrent.futures.wait(futures)

    # Sort devices by IP address
    import socket
    devices.sort(key=lambda x: socket.inet_aton(x['ip']))

    ui.print_devices_table(devices)
    ui.display_network_stats(devices, cidr)

if __name__ == "__main__":
    main()
