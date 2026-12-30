#!/usr/bin/env python3
"""IP Scanner - IP information and basic scanning"""

import socket
import json
import urllib.request
import sys


class IPScanner:
    """IP address information and scanning utilities"""
    
    @staticmethod
    def get_host_info(ip=None):
        """Get hostname and basic info for an IP"""
        if ip is None:
            ip = socket.gethostbyname(socket.gethostname())
        
        try:
            hostname = socket.gethostbyaddr(ip)[0]
            return {
                'ip': ip,
                'hostname': hostname,
                'success': True
            }
        except socket.herror:
            return {
                'ip': ip,
                'hostname': 'Not found',
                'success': False
            }
    
    @staticmethod
    def get_public_ip():
        """Try to determine public IP using external services"""
        try:
            # Try multiple services for redundancy
            services = [
                'https://api64.ipify.org',
                'https://ifconfig.me/ip',
                'https://api.ipify.org'
            ]
            
            for service in services:
                try:
                    req = urllib.request.Request(service, headers={'User-Agent': 'Mozilla/5.0'})
                    with urllib.request.urlopen(req, timeout=5) as response:
                        return response.read().decode('utf-8').strip()
                except:
                    continue
        except Exception as e:
            pass
        
        return None
    
    @staticmethod
    def whois_lookup(domain_or_ip):
        """Basic WHOIS lookup using available tools"""
        try:
            import subprocess
            result = subprocess.run(
                ['whois', domain_or_ip],
                capture_output=True, text=True, timeout=10
            )
            return result.stdout
        except Exception:
            return f"WHOIS lookup failed for: {domain_or_ip}"