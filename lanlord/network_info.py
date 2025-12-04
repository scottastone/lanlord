import netifaces
import socket
import struct

def get_default_gateway():
    """Returns the default gateway IP address."""
    gws = netifaces.gateways()
    return gws['default'][netifaces.AF_INET][0]

def get_local_interface_info():
    """
    Returns a dictionary containing:
    - ip: Local IP address
    - netmask: Subnet mask
    - interface: Interface name
    - cidr: CIDR notation (e.g., 192.168.1.0/24)
    """
    gws = netifaces.gateways()
    interface = gws['default'][netifaces.AF_INET][1]
    
    addrs = netifaces.ifaddresses(interface)
    ip_info = addrs[netifaces.AF_INET][0]
    
    ip = ip_info['addr']
    netmask = ip_info['netmask']
    
    # Calculate CIDR
    cidr_bits = sum([bin(int(x)).count('1') for x in netmask.split('.')])
    
    # Calculate Network Address
    ip_int = struct.unpack('!I', socket.inet_aton(ip))[0]
    mask_int = struct.unpack('!I', socket.inet_aton(netmask))[0]
    network_int = ip_int & mask_int
    network_ip = socket.inet_ntoa(struct.pack('!I', network_int))
    
    cidr = f"{network_ip}/{cidr_bits}"
    
    return {
        "ip": ip,
        "netmask": netmask,
        "interface": interface,
        "cidr": cidr,
        "gateway": get_default_gateway()
    }
