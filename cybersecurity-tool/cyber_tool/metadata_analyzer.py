#!/usr/bin/env python3
"""Metadata Analyzer - File and data metadata extraction"""

import json
import os
import sys
import struct
import base64
from datetime import datetime


class MetadataAnalyzer:
    """Metadata extraction from various file types and data"""
    
    @staticmethod
    def get_file_metadata(filepath):
        """Extract file system metadata"""
        try:
            stat = os.stat(filepath)
            return {
                'filepath': filepath,
                'filename': os.path.basename(filepath),
                'size': stat.st_size,
                'created': datetime.fromtimestamp(stat.st_ctime).isoformat() if hasattr(datetime, 'fromtimestamp') else 'N/A',
                'modified': datetime.fromtimestamp(stat.st_mtime).isoformat() if hasattr(datetime, 'fromtimestamp') else 'N/A',
                'accessed': datetime.fromtimestamp(stat.st_atime).isoformat() if hasattr(datetime, 'fromtimestamp') else 'N/A',
                'permissions': oct(stat.st_mode),
                'is_file': os.path.isfile(filepath),
                'is_dir': os.path.isdir(filepath)
            }
        except Exception as e:
            return {'error': str(e), 'filepath': filepath}
    
    @staticmethod
    def get_json_metadata(data_or_path):
        """Extract metadata from JSON data"""
        try:
            if isinstance(data_or_path, str):
                with open(data_or_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
            else:
                data = data_or_path
            
            if isinstance(data, dict):
                return {
                    'keys': list(data.keys()),
                    'num_keys': len(data),
                    'has_timestamps': any('date' in k.lower() or 'time' in k.lower() or 'created' in k.lower() 
                                        for k in data.keys()),
                    'success': True
                }
            else:
                return {'success': False, 'error': 'Not a JSON object'}
        except Exception as e:
            return {'error': str(e), 'success': False}
    
    @staticmethod
    def basic_analysis(data):
        """Basic metadata analysis of any data"""
        if isinstance(data, bytes):
            return {
                'size': len(data),
                'hex_start': data[:50].hex() if data else 'empty',
                'is_base64': bool(base64.b64encode(data).startswith(b'data:')),
                'entropy_estimate': len(data)  # Simplified
            }
        elif isinstance(data, str):
            return {
                'length': len(data),
                'starts_with': data[:50] if data else '',
                'word_count': len(data.split()) if data else 0
            }
        else:
            return {'type': type(data).__name__, 'success': True}