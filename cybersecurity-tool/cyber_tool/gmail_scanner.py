#!/usr/bin/env python3
"""Gmail Scanner - Gmail-related checks and information"""

import json
import urllib.request
import socket


class GmailScanner:
    """Gmail-related scanning utilities"""
    
    @staticmethod
    def validate_email(email):
        """Basic Gmail email validation"""
        if not email or '@' not in email:
            return {'valid': False, 'domain': None, 'username': None}
        
        parts = email.split('@')
        if len(parts) != 2:
            return {'valid': False, 'domain': None, 'username': None}
        
        username, domain = parts
        
        # Check if it's a Gmail domain
        is_gmail = domain.lower() in ['gmail.com', 'googlemail.com']
        
        return {
            'valid': True,
            'domain': domain,
            'username': username,
            'is_gmail': is_gmail,
            'full_email': email
        }
    
    @staticmethod
    def check_gmail_format(email):
        """Check if email follows Gmail conventions"""
        validation = GmailScanner.validate_email(email)
        
        if not validation['valid']:
            return validation
        
        username = validation['username']
        
        # Gmail specific checks
        checks = {
            'has_dot': '.' in username,
            'has_plus': '+' in username,
            'has_underscore': '_' in username,
            'has_hyphen': '-' in username,
            'username_length': len(username),
            'uses_plus_aliasing': '+' in username and validation['valid']
        }
        
        return {
            **validation,
            'gmail_checks': checks
        }
    
    @staticmethod
    def get_domain_info(domain):
        """Get basic domain information via DNS"""
        try:
            # Try to MX records for mail server info
            records = socket.getaddrinfo(domain, 'mail', socket.AF_UNSPEC, socket.SOCK_STREAM)
            mx_servers = [str(r[4][0]) for r in records if 'mail' in str(r[4]).lower()]
            
            return {
                'domain': domain,
                'mx_servers_found': mx_servers if mx_servers else [],
                'success': True
            }
        except Exception as e:
            return {
                'domain': domain,
                'mx_servers_found': [],
                'error': str(e),
                'success': False
            }