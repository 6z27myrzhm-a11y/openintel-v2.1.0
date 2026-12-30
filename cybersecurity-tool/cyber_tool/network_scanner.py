#!/usr/bin/env python3
"""Network Scanner - Basic network scanning utilities"""

import socket
import concurrent.futures
import threading


class NetworkScanner:
    """Network scanning and port detection utilities"""
    
    @staticmethod
    def scan_port(host, port, timeout=1.0):
        """Scan a single port on a host"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            result = sock.connect_ex((host, port))
            sock.close()
            return port, result == 0  # 0 means open
        except Exception:
            return port, False
    
    @staticmethod
    def scan_host_ports(host, port_range=(1, 1024), max_workers=50, timeout=1.0):
        """Scan multiple ports on a host"""
        open_ports = []
        lock = threading.Lock()
        
        # Generate port list
        ports = list(range(port_range[0], port_range[1] + 1))
        
        def scan_with_lock(port):
            port, is_open = NetworkScanner.scan_port(host, port, timeout)
            if is_open:
                with lock:
                    open_ports.append(port)
            return port, is_open
        
        # Use ThreadPoolExecutor for parallel scanning
        with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {executor.submit(scan_with_lock, port): port for port in ports}
            concurrent.futures.wait(futures)
        
        return sorted(open_ports)
    
    @staticmethod
    def get_local_ip():
        """Get the local machine's primary IP address"""
        try:
            # Connect to a remote address to determine local IP
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                s.connect(("8.8.8.8", 80))
                return s.getsockname()[0]
        except Exception:
            return "127.0.0.1"
    
    @staticmethod
    def local_network_scan(network_range=None, timeout=1.0):
        """Simple local network discovery (ICMP ping sweep light)"""
        if network_range is None:
            local_ip = NetworkScanner.get_local_ip()
            # Derive /24 network
            parts = local_ip.rsplit('.', 1)
            if len(parts) == 2:
                network_range = f"{parts[0]}.0/24"
            else:
                network_range = "192.168.1.0/24"
        
        # Note: Full network scanning requires appropriate permissions
        # This is a basic structure
        return {
            'network_range': network_range,
            'note': 'Full network discovery requires admin privileges',
            'success': True
        }