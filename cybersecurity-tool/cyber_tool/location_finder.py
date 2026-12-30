#!/usr/bin/env python3
"""Location Finder - IP and phone location detection"""

import json
import urllib.request
import socket
from .phone_scanner import PhoneScanner


class LocationFinder:
    """Location detection utilities"""
    
    @staticmethod
    def get_ip_location(ip=None):
        """Get approximate location for an IP address"""
        if ip is None:
            ip = socket.gethostbyname(socket.gethostname())
        
        try:
            # Use free IP geolocation API
            url = f"https://ipapi.co/{ip}/json/"
            req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=10) as response:
                data = json.loads(response.read().decode('utf-8'))
                return {
                    'ip': ip,
                    'city': data.get('city', 'Unknown'),
                    'region': data.get('region', 'Unknown'),
                    'region_code': data.get('region_code', 'Unknown'),
                    'country': data.get('country_name', 'Unknown'),
                    'country_code': data.get('country_code', 'Unknown'),
                    'latitude': data.get('latitude'),
                    'longitude': data.get('longitude'),
                    'timezone': data.get('timezone'),
                    'isp': data.get('org', 'Unknown'),
                    'success': True
                }
        except Exception as e:
            return {
                'ip': ip,
                'city': 'Unknown',
                'region': 'Unknown',
                'country': 'Unknown',
                'error': str(e),
                'success': False
            }
    
    @staticmethod
    def get_phone_location(phone):
        """Get approximate location info from phone number"""
        # First validate and extract country code
        scanner = PhoneScanner()
        phone_info = scanner.basic_info(phone)
        
        country = phone_info.get('country_code', 'Unknown')
        
        # Return basic info with country
        return {
            'phone': phone,
            'country': country,
            'valid': phone_info.get('valid', False),
            'note': 'Precise location requires carrier data; this is country-level info'
        }