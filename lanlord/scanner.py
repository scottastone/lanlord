from scapy.all import ARP, Ether, srp
from mac_vendor_lookup import MacLookup
import socket
import sys
import os

# Initialize MacLookup
mac_lookup = MacLookup()

# Handle frozen state (PyInstaller)
if getattr(sys, 'frozen', False):
    # In PyInstaller, data files are in sys._MEIPASS
    base_path = sys._MEIPASS
    mac_lookup.cache_path = os.path.join(base_path, "mac-vendors.txt")

def update_vendors_db():
    """Updates the MAC vendor database."""
    print("Updating MAC vendor database...")
    try:
        mac_lookup.update_vendors()
        print("Successfully updated MAC vendor database.")
    except Exception as e:
        print(f"Error updating MAC vendor database: {e}")

def scan_network(cidr, interface):
    """
    Performs an ARP scan on the given CIDR range.
    Returns a list of dictionaries containing 'ip' and 'mac'.
    """
    # Create ARP packet
    arp = ARP(pdst=cidr)
    ether = Ether(dst="ff:ff:ff:ff:ff:ff")
    packet = ether/arp

    # Send packet and receive response
    # verbose=0 suppresses scapy output
    result = srp(packet, iface=interface, timeout=3, verbose=0)[0]

    devices = []
    for sent, received in result:
        devices.append({'ip': received.psrc, 'mac': received.hwsrc})

    return devices

def get_mac_vendor(mac):
    """Resolves MAC address to vendor using mac-vendor-lookup."""
    import warnings
    try:
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=RuntimeWarning, message=".*AsyncMacLookup.*")
            return mac_lookup.lookup(mac)
    except Exception:
        return "Unknown"

def get_hostname(ip, interface=None):
    """Resolves IP to hostname using DNS and mDNS."""
    # Try standard DNS first
    try:
        hostname = socket.gethostbyaddr(ip)[0]
        return hostname
    except socket.herror:
        pass

    # Try mDNS (Multicast DNS)
    try:
        from scapy.all import IP, UDP, DNS, DNSQR, sendp, AsyncSniffer, Ether
        import warnings
        
        # Suppress the confusing AsyncMacLookup warning if it appears
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore", category=RuntimeWarning, message=".*AsyncMacLookup.*")

        # Construct reverse IP domain for PTR query
        reverse_ip = ".".join(reversed(ip.split("."))) + ".in-addr.arpa"
        
        # Multicast MAC for 224.0.0.251 is 01:00:5e:00:00:fb
        packet = Ether(dst="01:00:5e:00:00:fb")/IP(dst="224.0.0.251")/UDP(sport=5353, dport=5353)/DNS(rd=1, qd=DNSQR(qname=reverse_ip, qtype="PTR"))
        
        # Strict filter to match the specific question name
        qname_bytes = reverse_ip.encode('utf-8') if isinstance(reverse_ip, str) else reverse_ip
        if not qname_bytes.endswith(b'.'):
            qname_bytes += b'.'
            
        def match_dns_response(p):
            if not p.haslayer(DNS) or p[DNS].qr != 1:
                return False
            
            # Check if Question section matches
            if p[DNS].qd and p[DNS].qd.qname == qname_bytes:
                return True
                
            # Check if any Answer record matches
            if p[DNS].an:
                for i in range(p[DNS].ancount):
                    if p[DNS].an[i].rrname == qname_bytes:
                        return True
            return False

        # Start sniffing before sending to avoid missing the response
        # We filter by port 5353 first (BPF) to reduce load, then lfilter for specific packet
        sniffer = AsyncSniffer(filter="udp port 5353", lfilter=match_dns_response, count=1, timeout=3, iface=interface)
        sniffer.start()
        
        import time
        time.sleep(0.2) # Give sniffer time to start
        
        # Send the query (Layer 2)
        sendp(packet, verbose=0, iface=interface)
        
        # Wait for response
        sniffer.join()
        results = sniffer.results
        
        if results:
            response = results[0]
            if response.haslayer(DNS) and response[DNS].an:
                # Extract hostname from answer
                for i in range(response[DNS].ancount):
                    rr = response[DNS].an[i]
                    if rr.type == 12: # PTR
                        hostname = rr.rdata.decode('utf-8')
                        if hostname.endswith('.'):
                            hostname = hostname[:-1]
                        return hostname
    except Exception:
        pass

    return "Unknown"

def ping_device(ip, mac, interface=None):
    """Pings a device using ICMP over Layer 2 to avoid ARP lookups."""
    from scapy.all import Ether, IP, ICMP, srp1
    
    packet = Ether(dst=mac)/IP(dst=ip)/ICMP()
    reply = srp1(packet, timeout=1, verbose=0, iface=interface)
    return reply is not None
