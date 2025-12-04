from rich.console import Console
from rich.table import Table
from rich.align import Align
from rich.panel import Panel
from rich.text import Text

console = Console()

def print_network_summary(gateway, interface, subnet, ip):
    """Prints a summary of the network configuration."""
    grid = Table.grid(expand=True)
    grid.add_column(justify="center", ratio=1)
    grid.add_column(justify="center", ratio=1)
    grid.add_column(justify="center", ratio=1)
    grid.add_column(justify="center", ratio=1)

    grid.add_row(
        f"[bold cyan]Interface:[/bold cyan] {interface}",
        f"[bold cyan]IP:[/bold cyan] {ip}",
        f"[bold cyan]Gateway:[/bold cyan] {gateway}",
        f"[bold cyan]Subnet:[/bold cyan] {subnet}"
    )

    panel = Panel(
        grid,
        title="[bold green]Network Information[/bold green]",
        border_style="green"
    )
    console.print(panel)

def print_devices_table(devices):
    """Prints a table of discovered devices."""
    table = Table(title="Discovered Devices", show_header=True, header_style="bold magenta")
    table.add_column("IP Address", style="cyan")
    table.add_column("MAC Address", style="green")
    table.add_column("Vendor", style="yellow")
    table.add_column("Hostname", style="blue")
    table.add_column("Ping", justify="center")

    for device in devices:
        ping_status = "✅" if device.get('ping') else "❌"
        table.add_row(
            device['ip'],
            Text(device['mac'], style="green"),
            device['vendor'],
            device['hostname'],
            ping_status
        )

    console.print(table)

def display_network_stats(devices, cidr):
    """Displays network statistics."""
    import ipaddress
    
    try:
        network = ipaddress.IPv4Network(cidr, strict=False)
        total_hosts = network.num_addresses - 2 # Exclude network and broadcast
        active_hosts = len(devices)
        utilization = (active_hosts / total_hosts) * 100 if total_hosts > 0 else 0
        
        stats_text = f"\n[bold]Total Devices Found:[/bold] {active_hosts} / {total_hosts} ({utilization:.1f}% utilized)"
        console.print(Align.center(stats_text))
    except ValueError:
        pass
