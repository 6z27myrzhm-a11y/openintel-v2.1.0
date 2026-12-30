#!/usr/bin/env python3
"""Image Extractor - EXIF/metadata extraction from images"""

import os
import sys

try:
    from PIL import Image
    from PIL.ExifTags import TAGS, GPSTAGS
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False


def extract_exif(image_path):
    """Extract EXIF metadata from an image file.
    
    Returns dictionary with metadata including:
    - GPS coordinates (if available)
    - Camera make/model
    - Capture date/time
    - Other EXIF tags
    - File information
    """
    if not PIL_AVAILABLE:
        return {'error': 'PIL/Pillow not installed', 'success': False}
    
    if not os.path.exists(image_path):
        return {'error': f'File not found: {image_path}', 'success': False}
    
    try:
        img = Image.open(image_path)
        exif_data = img._getexif()
        
        if not exif_data:
            return {'error': 'No EXIF data found', 'success': False}
        
        metadata = {
            'filename': os.path.basename(image_path),
            'success': True,
        }
        
        # Extract relevant EXIF tags
        for tag_id, value in exif_data.items():
            tag_name = TAGS.get(tag_id, tag_id)
            
            # GPS Info - special handling
            if tag_name == 'GPSInfo':
                gps_data = {}
                for gps_tag_id, gps_value in value.items():
                    gps_tag_name = GPSTAGS.get(gps_tag_id, gps_tag_id)
                    gps_data[gps_tag_name] = gps_value
                # Convert GPS to decimal degrees
                lat_ref = gps_data.get(1, '')  # Latitude reference
                lat = _convert_gps_to_degrees(gps_data.get(2, []), lat_ref)
                lon_ref = gps_data.get(3, '')  # Longitude reference
                lon = _convert_gps_to_degrees(gps_data.get(4, []), lon_ref)
                
                metadata['gps'] = {
                    'latitude': lat,
                    'longitude': lon,
                    'latitude_ref': lat_ref,
                    'longitude_ref': lon_ref,
                }
                continue
            
            # DateTime - special format
            if tag_name in ['DateTime', 'DateTimeOriginal', 'DateTimeDigitized']:
                metadata[tag_name] = str(value)
                continue
            
            # Camera Make and Model
            if tag_name in ['Make', 'Model']:
                metadata[tag_name] = str(value)
                continue
            
            # Image Description
            if tag_name == 'ImageDescription':
                metadata[tag_name] = str(value)
                continue
            
            # Store other tags (limit to avoid flooding)
            if len(metadata) < 15:  # Keep it concise
                metadata[tag_name] = value
        
        return metadata
        
    except Exception as e:
        return {'error': str(e), 'success': False}


def _convert_gps_to_degrees(coords, ref):
    """Convert GPS coordinates from EXIF format to decimal degrees."""
    try:
        if len(coords) < 3:
            return 0.0
        
        degrees = float(coords[0])
        minutes = float(coords[1])
        seconds = float(coords[2])
        
        result = round(degrees + minutes / 60.0 + seconds / 3600.0, 6)
        
        # Apply reference (S or W are negative)
        if ref and ref.startswith(('S', 'W')):
            result = -result
        
        return result
    except (ValueError, TypeError, IndexError):
        return 0.0


def get_image_info(image_path):
    """Get basic image information without full EXIF extraction."""
    if not PIL_AVAILABLE:
        return {'error': 'PIL/Pillow not installed', 'success': False}
    
    if not os.path.exists(image_path):
        return {'error': f'File not found: {image_path}', 'success': False}
    
    try:
        img = Image.open(image_path)
        stat = os.stat(image_path)
        
        return {
            'filename': os.path.basename(image_path),
            'width': img.width,
            'height': img.height,
            'format': img.format,
            'mode': img.mode,
            'file_size': stat.st_size,
            'success': True,
        }
    except Exception as e:
        return {'error': str(e), 'success': False}


def main():
    """CLI entry point for image extraction."""
    print("""
    🖼️  OpenIntel Image Extractor
    Extracts EXIF metadata and GPS location from images
    """)
    
    if len(sys.argv) < 2:
        print("Usage: python -m cyber_tool.image_extract <image_path>")
        print("   or: python -m cyber_tool.main image <image_path>")
        return
    
    image_path = sys.argv[1] if len(sys.argv) > 1 else sys.argv[1]
    
    # Try EXIF extraction
    result = extract_exif(image_path)
    
    if not result.get('success', False):
        print(f"❌ Error: {result.get('error', 'Unknown')}")
        return
    
    # Display results
    info = result.get('gps', {})
    if 'latitude' in info and 'longitude' in info:
        lat = info['latitude']
        lon = info['longitude']
        if lat != 0.0 or lon != 0.0:
            print(f"📍 GPS Location: {lat}, {lon}")
            print(f"   Google Maps: https://maps.google.com/?q={lat},{lon}")
    
    if 'DateTime' in result:
        print(f"📅 Capture Time: {result['DateTime']}")
    
    if 'Make' in result or 'Model' in result:
        make = result.get('Make', 'Unknown')
        model = result.get('Model', 'Unknown')
        print(f"📷 Camera: {make} {model}")
    
    print(f"📄 File: {result.get('filename', 'N/A')}")
    print(f"💾 Size: {result.get('file_size', 'N/A')} bytes")


if __name__ == '__main__':
    main()