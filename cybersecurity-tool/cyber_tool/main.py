#!/usr/bin/env python3
"""OpenIntel - Advanced OSINT Toolkit v2.1.0
Kapsamlı OSINT ve veri topluğu araç seti
Desteklenen sistem: Kali Linux, Ubuntu, Debian, Arch ve diğer Linux distribütülleri
Also works: Windows, macOS via Python 3
"""

__version__ = "2.1.0"
__description__ = "Gelişmiş OSINT & Veri Topluluk Aracı"

import sys
import os
import argparse
import platform
import json
import re
import subprocess
import hashlib
import base64
from datetime import datetime, timedelta


def print_banner():
    """OpenIntel uygulaması bannerı."""
    print("""
    ╔══════════════════════════════════════════════════════════════════════╗
    ║                                                                     ║
    ║   🔬  OPENINTEL - GELİŞMİŞ OSINT TOOLKIT                           ║
    ║   Version: """ + __version__ + """                                     ║
    ║   Platform: Linux-compatible (Kali, Ubuntu, Arch, vb.)              ║
    ║                                                                     ║
    ║   Özellikler: IP, Telefon, Görsel, Eposta, Metadata, Network         ║
    ║                                                                     ║
    ║   ⚠️  Sadece yetkili kullanım için!                                  ║
    ║                                                                     ║
    ╚══════════════════════════════════════════════════════════════════════╝
    """)

    # Sistem bilgisini göster
    system = platform.system()
    print(f"   Sistem: {system}")
    if system == 'Linux':
        print("   🐧 Kali Linux uyumlu modu aktif - Tüm özellikler çalışıyor")


# ============================================================================
# GÜVENLI MODÜL İÇİMALarı
# ============================================================================

def safe_import(module_name):
    """Modulu güvenli bir şekilde içeriaktar, yoksa None döndür."""
    try:
        __import__(module_name)
        return __import__(module_name)
    except ImportError:
        return None


# ============================================================================
# IP MODÜLÜ - IP Intel, ISP ve ASN Bilgileri
# ============================================================================

def get_host_info(ip=None):
    """IP adresi için hostname ve temel bilgi getir."""
    import socket
    try:
        if ip is None:
            ip = '127.0.0.1'
        hostname = socket.gethostbyaddr(ip)[0]
        return {'ip': ip, 'hostname': hostname, 'success': True}
    except socket.herror:
        return {'ip': ip, 'hostname': 'Bulunamadı', 'success': False}
    except Exception as e:
        return {'ip': ip, 'hostname': f'Hata: {str(e)[:50]}', 'success': False}


def get_public_ip():
    """Dış IP adresini belirlemek için dış hizmetler kullan."""
    services = [
        'https://api64.ipify.org',
        'https://ifconfig.me/ip',
        'https://api.ipify.org'
    ]
    for service in services:
        try:
            import urllib.request
            req = urllib.request.Request(service, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=5) as response:
                ip = response.read().decode('utf-8').strip()
                # Basit validasyon
                if ip and '.' in ip and len(ip.split('.')) == 4:
                    return ip
        except:
            continue
    return None


def parse_whois_ip(ip):
    """IP adresi için ISP, ASN ve country bilgisi WHOIS üzerinden."""
    try:
        result = subprocess.run(
            ['whois', ip],
            capture_output=True, text=True, timeout=15
        )
        whois_data = result.stdout

        # ASN bilgisi
        asn = 'Biliniyor'
        isp = 'Biliniyor'
        country = 'Biliniyor'

        # WHOIS verisinden ASN çıkar
        asn_matches = re.findall(r'AS([0-9]+)', whois_data)
        if asn_matches:
            asn = f"AS{asn_matches[0]}"  # İlk ASN'yi al

        # ISP/Org bilgisi
        org_match = re.search(r'org:.+?\n', whois_data, re.IGNORECASE)
        if org_match:
            isp = org_match.group(0).replace('org:', '').strip()[:80]

        # Country bilgisi
        country_match = re.search(r'country:.+?\n', whois_data, re.IGNORECASE)
        if country_match:
            country = country_match.group(0).replace('country:', '').strip()[:50]

        return {
            'ip': ip,
            'isp': isp,
            'asn': asn,
            'country': country,
            'success': True
        }
    except Exception as e:
        return {'error': str(e), 'ip': ip, 'success': False}


# ============================================================================
# TELEFON MODÜLÜ - Telefon Numarası Analizi
# ============================================================================

def validate_phone(phone):
    """Telefon numarasını validate et ve kategorize et."""
    try:
        import re
        digits = re.sub(r'\D', '', phone)
        result = {
            'valid': 7 <= len(digits) <= 15,
            'digits': digits,
            'number': phone,
            'country_code': 'Bilinmiyor'
        }

        # Country code detection with more patterns
        country_patterns = {
            '1': 'ABD/Kanada (11 haneli)',
            '44': 'İstanbul/Britanya (10-11 haneli)',
            '91': 'Hindistan (10-13 haneli)',
            '33': 'Fransa (9-10 haneli)',
            '39': 'İtalya (10 haneli)',
            '49': 'Almanya (10-11 haneli)',
            '81': 'Japonya (10-12 haneli)',
            '55': 'Brezilya (10-11 haneli)',
            '61': 'Avustralya (9-10 haneli)',
            '52': 'Meksika (10-11 haneli)',
        }

        for code, desc in country_patterns.items():
            if digits.startswith(code) and len(digits) >= 7:
                result['country_code'] = desc
                break
        else:
            # Eğer belirtilmemişse basit kontroller
            if len(digits) == 11 and digits.startswith('1'):
                result['country_code'] = 'ABD/Kanada (11 haneli)'
            elif len(digits) >= 10 and digits.startswith('44'):
                result['country_code'] = 'UK/Mobilya kodu'

        return result
    except Exception as e:
        return {'error': str(e), 'number': phone, 'valid': False}


# ============================================================================
# GÖRSEL MODÜLÜ - Resim EXIF ve Güvenli Analiz
# ============================================================================

def extract_exif_safe(image_path):
    """Resimden EXIF meta verilerini güvenle çıkar."""
    try:
        from PIL import Image
        from PIL.ExifTags import TAGS, GPSTAGS

        # Dosya var mı kontrolü
        if not os.path.exists(image_path):
            return {'error': 'Dosya bulunamadı: ' + image_path, 'success': False}

        img = Image.open(image_path)
        exif_data = img._getexif()

        if not exif_data:
            return {'error': 'Resimde EXIF verisi bulunamadı', 'success': False}

        metadata = {}
        gps_info = None

        for tag_id, value in exif_data.items():
            tag_name = TAGS.get(tag_id, tag_id)

            # GPS Info özel işleme
            if tag_name == 'GPSInfo':
                gps_info = value
                continue

            # DateTime - formatı standardla
            if tag_name in ['DateTime', 'DateTimeOriginal', 'DateTimeDigitized']:
                if isinstance(value, str):
                    metadata[tag_name] = value
                else:
                    metadata[tag_name] = str(value)[:50]
                continue

            # Camera Make and Model
            if tag_name in ['Make', 'Model']:
                if isinstance(value, str):
                    metadata[tag_name] = value[:60]
                continue

            # Image Description
            if tag_name == 'ImageDescription':
                if isinstance(value, str):
                    metadata[tag_name] = value[:100]
                continue

            # Başka tüm EXIF tag'leri (limitli miktarda)
            if len(metadata) < 15:  # Çok fazla bilgi almaktan kaçının
                if isinstance(value, (str, int, float)):
                    metadata[tag_name] = value

        # GPS Koordinatlarını parse et (varsa)
        gps_coords = None
        if gps_info:
            try:
                ref = gps_info.get(1, '')  # Latitude reference
                lat = _convert_gps_to_degrees(gps_info.get(2, []), ref)
                lon_ref = gps_info.get(3, '')  # Longitude reference
                lon = _convert_gps_to_degrees(gps_info.get(4, []), lon_ref)
                gps_coords = {'latitude': lat, 'longitude': lon}
                # Referansı da ekle
                if ref and ref.startswith(('S', 'W')):
                    gps_coords['south_or_west'] = True
            except:
                gps_coords = {'error': 'GPS parse edilemedi'}

        # Dosya bilgisi
        try:
            stat = os.stat(image_path)
            metadata['filename'] = os.path.basename(image_path)
            metadata['file_size'] = stat.st_size
            metadata['modified'] = datetime.fromtimestamp(stat.st_mtime).isoformat()
            metadata['created'] = datetime.fromtimestamp(stat.st_ctime).isoformat() if hasattr(datetime.fromtimestamp, '__call__') else 'Biliniyor'
        except:
            metadata['filename'] = os.path.basename(image_path)
            metadata['file_size'] = 'Biliniyor'

        metadata['gps'] = gps_coords
        metadata['success'] = True
        return metadata

    except ImportError:
        return {'error': 'PIL/Pillow kütüphanesi yüklü değil', 'success': False}
    except Exception as e:
        return {'error': f'Resim analiz hatası: {str(e)[:100]}', 'success': False}


def _convert_gps_to_degrees(coords, ref):
    """GPS koordinatlarını ondalık dereceye çevir."""
    try:
        if len(coords) < 3:
            return 0.0
        degrees = float(coords[0])
        minutes = float(coords[1])
        seconds = float(coords[2])
        result = round(degrees + minutes / 60.0 + seconds / 3600.0, 6)
        # Referansı uygula (S veya W negatif)
        if ref and ref.startswith(('S', 'W')):
            result = -result
        return result
    except (ValueError, TypeError, IndexError):
        return 0.0


# ============================================================================
# EPOSTA MODÜLÜ - Eposta Platformu Takibi ve Analizi
# ============================================================================

def analyze_email_safe(email):
    """Eposta adresi analizi - güvenli versiyon."""
    try:
        if not email or '@' not in email:
            return {'valid': False, 'error': 'Geçersiz eposta formatı'}

        parts = email.split('@')
        if len(parts) != 2:
            return {'valid': False, 'error': 'Çok @ işareti var'}

        username, domain = parts[0], parts[1]
        is_gmail = domain.lower() in ['gmail.com', 'googlemail.com']

        # Format kontrolleri
        format_checks = {
            'has_dot': '.' in username,
            'has_plus': '+' in username,
            'has_underscore': '_' in username,
            'has_hyphen': '-' in username,
            'username_length': len(username),
        }

        # Platform tespiti
        platform_info = _detect_email_platform(domain)

        return {
            'valid': True,
            'email': email,
            'username': username,
            'domain': domain,
            'is_gmail': is_gmail,
            'format_checks': format_checks,
            'platform_info': platform_info
        }
    except Exception as e:
        return {'error': f'Eposta analizi hatası: {str(e)[:50]}', 'valid': False, 'email': email}


def _detect_email_platform(domain):
    """Eposta domainine göre platformı tespit et."""
    try:
        platform_map = {
            'gmail.com': 'Google Workspace / Gmail',
            'yahoo.com': 'Yahoo Mail',
            'outlook.com': 'Microsoft Outlook / Hotmail',
            'protonmail.com': 'ProtonMail (şifreli)',
            'icloud.com': 'Apple iCloud Mail',
            'mail.ru': 'Russian Mail (Mail.Ru)',
            'yandex.ru': 'Yandex Mail',
            'aol.com': 'AOL Mail',
            'zoho.com': 'Zoho Mail (iş)',
            'github.com': 'GitHub neredimiz',
        }
        return platform_map.get(domain.lower(), f'Genel domain: {domain}')
    except:
        return 'Platform tespiti hatası'


# ============================================================================
# METADATA MODÜLÜ - Dosya ve JSON Analizi
# ============================================================================

def analyze_file_safe(filepath):
    """Dosya metadata'sı güvenle analiz et."""
    try:
        if not os.path.exists(filepath):
            return {'error': 'Dosya bulunamadı: ' + filepath, 'success': False}

        stat = os.stat(filepath)
        created = datetime.fromtimestamp(stat.st_ctime)
        modified = datetime.fromtimestamp(stat.st_mtime)
        accessed = datetime.fromtimestamp(stat.st_atime)

        # Tarih formatlarını human-readable yap
        created_str = created.strftime('%Y-%m-%d %H:%M:%S')
        modified_str = modified.strftime('%Y-%m-%d %H:%M:%S')
        accessed_str = accessed.strftime('%Y-%m-%d %H:%M:%S')

        return {
            'filepath': filepath,
            'filename': os.path.basename(filepath),
            'size': stat.st_size,
            'created': created_str,
            'modified': modified_str,
            'accessed': accessed_str,
            'permissions': oct(stat.st_mode),
            'is_absolute': os.path.isabs(filepath),
            'success': True
        }
    except Exception as e:
        return {'error': f'Dosya metadata hatası: {str(e)[:80]}', 'success': False}


def analyze_json_safe(data):
    """JSON verisi yapısı ve metadata'sı analiz et."""
    try:
        if isinstance(data, str):
            # Boş veya boşluk içeren string'leri kontrol et
            if not data or data.isspace():
                return {'error': 'Boş veri', 'success': False}
            data = json.loads(data)

        if isinstance(data, dict):
            # Zaman anahtarlarını daha iyi tespit
            timestamp_keys = []
            for key in data.keys():
                key_lower = key.lower()
                if any(x in key_lower for x in ['date', 'time', 'created', 'updated', 'timestamp', 'epoch']):
                    timestamp_keys.append(key)

            has_timestamp = len(timestamp_keys) > 0

            # Tarih değerlerini kontrol et
            timestamp_info = {}
            for key in timestamp_keys:
                val = str(data[key])[:20]
                timestamp_info[key] = val

            return {
                'num_keys': len(data),
                'keys': list(data.keys()),
                'has_timestamps': has_timestamp,
                'timestamp_keys': timestamp_keys,
                'timestamp_info': timestamp_info,
                'success': True
            }
        elif isinstance(data, list):
            return {
                'type': 'array',
                'length': len(data),
                'first_element_type': type(data[0]).__name__ if data else 'empty',
                'success': True
            }
        return {'type': type(data).__name__, 'success': True}
    except json.JSONDecodeError as e:
        return {'error': f'Geçersiz JSON: {str(e)[:50]}', 'success': False}
    except Exception as e:
        return {'error': f'JSON analizi hatası: {str(e)[:80]}', 'success': False}


# ============================================================================
# TELEFON PLATFORM MODÜLÜ
# ============================================================================

def analyze_phone_platform_safe(phone):
    """Telefon numarası platform/carrier detection - güvenli."""
    try:
        import re as regex
        digits = regex.sub(r'\D', '', phone)
        result = {'phone': phone, 'valid': 7 <= len(digits) <= 15}

        # Daha detaylı carrier patterns
        carrier_patterns = {
            r'^1[2-9]\d{9}$': 'ABD - North American Numbering Plan',
            r'^44[2-9]\d{8}$': 'UK - Mobil/Sabit',
            r'^91[2-9]\d{9}$': 'Hindistan - Mobil',
            r'^33[1-9]\d{8}$': 'Fransa - Mobil',
            r'^49[1-9]\d{8}$': 'Almanya - Mobil',
            r'^81[7-9]\d{9}$': 'Japonya - Mobil',
            r'^55[1-9]\d{8}$': 'Brezilya - Mobil',
            r'^61[2-9]\d{8}$': 'Avustralya - Mobil',
        }

        for pattern, platform in carrier_patterns.items():
            if regex.match(pattern, digits):
                result['detected_platform'] = platform
                break
        else:
            result['detected_platform'] = 'Bilinmeyen carrier/region'

        # Ekstra info
        if result['valid']:
            if digits.startswith('1') and len(digits) == 11:
                result['likely_region'] = 'ABD/Kanada'
            elif digits.startswith('44') and len(digits) >= 10:
                result['likely_region'] = 'Britannia'
            else:
                result['likely_region'] = 'Bilinmiyor'

        return result
    except Exception as e:
        return {'error': f'Telefon platform hatası: {str(e)[:50]}', 'phone': phone, 'valid': False}


# ============================================================================
# NETWORK MODÜLÜ - Port Tarama
# ============================================================================

def scan_ports_safe(host, port_range=(1, 100), timeout=2.0, max_workers=30):
    """Güvenli port tarama."""
    try:
        import socket
        import concurrent.futures
        import threading

        open_ports = []
        lock = threading.Lock()

        # Host validasyonu
        if not host:
            return {'error': 'Host belirtilmedi', 'open_ports': []}

        # Basit host doğrulama
        try:
            socket.gethostbyname(host)
        except socket.gaierror:
            return {'error': f'Host çözülemedi: {host}', 'open_ports': []}

        def scan_port(port):
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(timeout)
                result = s.connect_ex((host, port))
                s.close()
                return port, result == 0
            except:
                return port, False

        ports = list(range(max(1, port_range[0]), min(65535, port_range[1]) + 1))

        def scan_with_lock(port):
            port, is_open = scan_port(port)
            if is_open:
                with lock:
                    open_ports.append(port)
            return port, is_open

        # Port sayısını sınırla (maximum 500 port)
        if len(ports) > 500:
            ports = ports[:500]

        with concurrent.futures.ThreadPoolExecutor(max_workers=min(max_workers, len(ports))) as executor:
            futures = {executor.submit(scan_with_lock, port): port for port in ports}
            concurrent.futures.wait(futures)

        return {
            'host': host,
            'port_range': port_range,
            'open_ports': sorted(open_ports),
            'total_scanned': len(ports),
            'success': True
        }
    except Exception as e:
        return {'error': f'Port tarama hatası: {str(e)[:80]}', 'host': host, 'open_ports': []}


# ============================================================================
# SIMILAR NAME SEARCH MODÜLÜ
# ============================================================================

def get_similar_names(term, search_type='username'):
    """Benzer kullanıcı adları, eposta veya telefon numaraları oluştur."""
    try:
        if not term:
            return {'error': 'Ter belirtilmedi', 'similar': []}

        term = term.strip()
        results = []

        if search_type == 'username':
            # Username variouslonları
            t = term.lower()
            results.extend([
                f"{t}",
                f"{t}1",
                f"{t}.1",
                f"{t}@example.com",
                f"{t.lower()}",
                f"{t.upper()}",
                f"{t}_bot",
                f"{t}#1",
                f"_{t}",
                f"the{t}",
            ])

        elif search_type == 'email':
            # Eposta variouslonları
            if '@' in term:
                username, domain = term.split('@', 1)
            else:
                username = term
                domain = 'example.com'

            results.extend([
                f"{username}@{domain}",
                f"{username}.{domain}",
                f"{username}1@{domain}",
                f"{domain}",  # domain sadece
                f"{username}@gmail.com",
                f"{username}@yahoo.com",
                f"{username}@outlook.com",
                f"info@{domain}",
                f"admin@{domain}",
            ])
            # Domain variouslonları
            if '.' in domain:
                base, tld = domain.rsplit('.', 1)
                results.append(f"{username}@{base}.com")
                results.append(f"{username}@{base}.net")
                results.append(f"{username}@{base}.org")

        elif search_type == 'phone':
            # Telefon variouslonları
            digits = re.sub(r'\D', '', term)
            if len(digits) >= 10:
                # Yerel format
                local = digits[-10:]
                results.extend([
                    f"+1{local}",  # ABD formatı
                    f"{local}",    # Yerel
                    f"+90{local}",  # Türkiye formatı (varsayımı)
                    f"0{local}",   # Türkiye sıfır ile
                    f"00{local}",  # Uluslararası
                ])

        # Tekrarları kaldır ve sırala
        unique_results = list(dict.fromkeys(results))  # Order-preserving dedup
        return {'similar': unique_results[:20], 'search_type': search_type, 'original': term}

    except Exception as e:
        return {'error': f'Benzer isim hatası: {str(e)[:50]}', 'similar': [], 'search_type': search_type, 'original': term}


# ============================================================================
# CLI PARSE VE KOMUT HANDLERLARI
# ============================================================================

def setup_arg_parser():
    """Komut satırı argüman parser'ını kur."""
    parser = argparse.ArgumentParser(
        prog='openintel',
        description='🔬 OpenIntel - Gelişmiş OSINT Toolkit v2.1.0',
        epilog='Yetkili eğitim ve güvenlik testleri için. Tüm veriler sadece bilgilendirme amaçlı.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    subparsers = parser.add_subparsers(dest='command', help='Kullanılabilir modüller', required=False)

    # --- IP Modülü ---
    ip_parser = subparsers.add_parser('ip', help='IP inteligence toplama - ISP, ASN ve konum')
    ip_parser.add_argument('ip', nargs='?', default='8.8.8.8',
                           help='Analiz edilecek IP adresi (varsayılan: 8.8.8.8)')

    # --- Phone Modülü ---
    phone_parser = subparsers.add_parser('phone', help='Telefon numarası analizi ve country code')
    phone_parser.add_argument('phone', help='Analiz edilecek telefon numarası')

    # --- Image Modülü ---
    image_parser = subparsers.add_parser('image', help='Resim EXIF/metadata çıkarma ve GPS konumu')
    image_parser.add_argument('image', help='Analiz edilecek resim dosyası tam yolü')

    # --- Email Modülü ---
    email_parser = subparsers.add_parser('email', help='Eposta platformu takibi ve analiz')
    email_parser.add_argument('email', help='Analiz edilecek eposta adresi')

    email_platform_parser = subparsers.add_parser('email-platform', help='Eposta platformu takibi ve analiz')
    email_platform_parser.add_argument('email', help='Analiz edilecek eposta adresi')

    # --- Phone Platform Modülü ---
    phone_platform_parser = subparsers.add_parser('phone-platform', help='Telefon carrier/region tespiti')
    phone_platform_parser.add_argument('phone', help='Analiz edilecek telefon numarası')

    # --- Network Modülü ---
    net_parser = subparsers.add_parser('network', help='Network port taraması (TCP connect)')
    net_parser.add_argument('host', help='Tarama yapılacak host')
    net_parser.add_argument('port_range', nargs=2, metavar=('BAŞLANGIÇ', 'SON'),
                           help='Taranacak port aralığı (örnek: 1 100)')
    net_parser.add_argument('-w', '--workers', type=int, default=30,
                           help='Maksimum eşzamanlı tarama (varsayılan: 30)')
    net_parser.add_argument('-t', '--timeout', type=float, default=2.0,
                           help='Bağlantı zaman aşımı saniye cinsinden (varsayılan: 2.0)')

    # --- Metadata Modülü ---
    meta_parser = subparsers.add_parser('metadata', help='Dosya/metadata analizi')
    meta_parser.add_argument('file', nargs='?', default=None,
                            help='Analiz edilecek dosya tam yolu')
    meta_parser.add_argument('-d', '--data', help='JSON veri veya metin analizi')

    # --- Similar Name Search ---
    similar_parser = subparsers.add_parser('similar', help='Benzer isim/kullanıcı adı/eposta arama')
    similar_parser.add_argument('term', help='Aranacak ter veya kullanıcı adı')
    similar_parser.add_argument('--type', '-t', choices=['username', 'email', 'phone'],
                               default='username', help='Aranacak tür (varsayılan: username)')

    return parser


# ============================================================================
# KOMUT HANDLER FONKSİYONLARI
# ============================================================================

def cmd_ip(args):
    """IP komutunu handle et - IP intel, ISP ve ASN bilgileri."""
    ip = args.ip
    print(f"\n🔍 IP Inteligence: {ip}")

    # Hostname bilgisi
    info = get_host_info(ip)
    if info.get('success'):
        print(f"   Hostname: {info['hostname']}")
    else:
        print(f"   Hostname: {info.get('hostname', 'Biliniyor')}")

    # ISP ve ASN bilgisi
    isp_info = parse_whois_ip(ip)
    if isp_info.get('success'):
        print(f"   📡 ISP: {isp_info.get('isp', 'Biliniyor')}")
        print(f"   🏷️  ASN: {isp_info.get('asn', 'Biliniyor')}")
        print(f"   🌍 Ülke: {isp_info.get('country', 'Biliniyor')}")
    else:
        print(f"   ❌ WHOIS hatası: {isp_info.get('error', 'Bilinmeyen')}")


def cmd_phone(args):
    """Phone komutunu handle et."""
    phone = args.phone
    print(f"\n📞 Telefon Analizi: {phone}")

    result = validate_phone(phone)
    if result.get('valid'):
        print(f"   Geçerli: ✅")
        print(f"   TemizDigits: {result['digits']}")
        if result.get('country_code') and 'Bilinmiyor' not in result.get('country_code', ''):
            print(f"   Ülke/Kodu: {result['country_code']}")
        else:
            print(f"   Ülke/Kodu: Belirlenemedi (numara formatına bakın)")
    else:
        print(f"   ❌ Geçersiz format")


def cmd_image(args):
    """Image komutunu handle et - RESIM ANALİZİ."""
    image_path = args.image
    print(f"\n🖼️  Resim Analizi: {image_path}")

    # Dosya var mı kontrolü
    if not os.path.exists(image_path):
        print(f"   ❌ Dosya bulunamadı: {image_path}")
        return

    module = extract_exif_safe(image_path)

    if not module.get('success', False):
        print(f"   ❌ Resim analizi başarısız: {module.get('error', 'Bilinmeyen hata')}")
        return

    # Bilgileri göster
    filename = module.get('filename', 'Bilinmiyor')
    print(f"   📄 Dosya: {filename}")

    # GPS Koordinatları
    gps = module.get('gps', {})
    if gps and 'error' not in gps:
        lat = gps.get('latitude', 0)
        lon = gps.get('longitude', 0)
        if lat != 0 or lon != 0:
            print(f"   📍 GPS Koordinatları: {lat}, {lon}")
            # Google Maps linki
            try:
                maps_link = f"https://maps.google.com/?q={lat},{lon}"
                print(f"   🗺️  Google Maps: {maps_link}")
            except:
                pass
        else:
            print(f"   ⚠️  GPS verisi bulunamadı veya geçersiz")
    else:
        print(f"   ⚠️  GPS verisi bulunamadı")

    # Tarih/Zaman
    if 'DateTime' in module:
        print(f"   📅 Tarih/Zaman: {module['DateTime']}")

    # Kamera bilgisi
    if 'Make' in module:
        print(f"   📷 Kamera Markası: {module['Make']}")
    if 'Model' in module:
        print(f"   📸 Kamera Modeli: {module['Model']}")

    # Dosya boyutu
    file_size = module.get('file_size', 'Biliniyor')
    if isinstance(file_size, (int, float)):
        # Boyutu KB/MB formata çevir
        if file_size > 1024:
            size_str = f"{file_size / 1024:.1f} MB"
        else:
            size_str = f"{file_size} KB"
        print(f"   💾 Dosya Boyutu: {size_str}")
    else:
        print(f"   💾 Dosya Boyutu: {file_size}")

    # Diğer EXIF bilgileri
    other_tags = [k for k in module.keys() if k not in
                  ['filename', 'file_size', 'gps', 'DateTime', 'Make', 'Model', 'success']]
    if other_tags:
        print(f"   🔍 Diğer EXIF Etiketleri: {', '.join(other_tags[:5])}")
        if len(other_tags) > 5:
            print(f"            ... ve {len(other_tags) - 5} daha fazla")


def cmd_email(args):
    """Email komutunu handle eposta platformu takibi ve analiz."""
    email = args.email
    print(f"\n📧 Eposta Platform Analizi: {email}")

    result = analyze_email_safe(email)
    if not result.get('valid', False):
        print(f"   ❌ Geçersiz eposta formatı: {result.get('error', 'Bilinmeyen')}")
        return

    # Temel bilgiler
    print(f"   Geçerli: ✅")
    print(f"   Domain: {result['domain']}")
    print(f"   Kullanıcı Adı: {result['username']}")
    print(f"   Gmail/Google: {'Evet' if result['is_gmail'] else 'Hayır'}")

    # Platform
    platform_info = result.get('platform_info', 'Bilinmiyor')
    print(f"   Platform: {platform_info}")

    # Format detayları
    checks = result.get('format_checks', {})
    if checks:
        print(f"   Format Detayları:")
        print(f"      Nokta (.): {'Evet' if checks.get('has_dot') else 'Hayır'}")
        print(f"      + aliasing: {'Evet' if checks.get('has_plus') else 'Hayır'}")
        print(f"      Alt Çizgi (_): {'Evet' if checks.get('has_underscore') else 'Hayır'}")
        print(f"      Çizgi (-): {'Evet' if checks.get('has_hyphen') else 'Hayır'}")
        print(f"   Kullanıcı uzunluğu: {checks.get('username_length')} karakter")


def cmd_email_platform(args):
    """Email-platform komutunu handle et."""
    email = args.email
    print("Eposta Platform Analizi: " + email)

    result = analyze_email_safe(email)
    if not result.get('valid', False):
        print(f"   ❌ Geçersiz eposta formatı: {result.get('error', 'Bilinmeyen')}")
        return

    print(f"   Geçerli: ✅")
    print(f"   Domain: {result['domain']}")
    print(f"   Kullanıcı Adı: {result['username']}")
    print(f"   Gmail/Google: {'Evet' if result['is_gmail'] else 'Hayır'}")

    platform_info = result.get('platform_info', 'Bilinmiyor')
    print(f"   Platform: {platform_info}")

    checks = result.get('format_checks', {})
    if checks:
        print(f"   Format Detayları:")
        print(f"      Nokta (.): {'Evet' if checks.get('has_dot') else 'Hayır'}")
        print(f"      + aliasing: {'Evet' if checks.get('has_plus') else 'Hayır'}")
        print(f"      Alt Çizgi (_): {'Evet' if checks.get('has_underscore') else 'Hayır'}")
        print(f"      Çizgi (-): {'Evet' if checks.get('has_hyphen') else 'Hayır'}")
        print(f"   Kullanıcı uzunluğu: {checks.get('username_length')} karakter")


def cmd_phone_platform(args):
    """Phone-platform komutunu handle et."""
    phone = args.phone
    print(f"\n📱 Telefon Platform Analizi: {phone}")

    result = analyze_phone_platform_safe(phone)
    if result.get('valid'):
        print(f"   Geçerli: ✅")
        if result.get('detected_platform') and 'Bilinmeyen' not in result.get('detected_platform', ''):
            print(f"   Tespit Edilen: {result['detected_platform']}")
        else:
            print(f"   Tespit Edilen: Platform bilgisi yok")

        if result.get('likely_region') and 'Bilinmiyor' not in result.get('likely_region', ''):
            print(f"   Önceki Bölge: {result['likely_region']}")
    else:
        print(f"   ❌ Telefon formatı hatalı")


def cmd_network(args):
    """Network komutunu handle et."""
    host = args.host
    port_range = args.port_range
    timeout = args.timeout
    workers = args.workers

    print(f"\n🌐 Network Tarama: {host} (portlar {port_range[0]}-{port_range[1]})")

    result = scan_ports_safe(host, port_range, timeout, workers)

    if result.get('success'):
        open_ports = result.get('open_ports', [])
        scanned = result.get('total_scanned', 0)
        if open_ports:
            print(f"   ✅ Açık portlar ({scanned} tarandı): {open_ports}")
        else:
            print(f"   ⚠️  Açık port bulunamadı ({scanned} port tarandı)")
    else:
        print(f"   ❌ Tarama hatası: {result.get('error', 'Bilinmeyen')}")


def cmd_metadata(args):
    """Metadata komutunu handle et."""
    filepath = args.file
    data_arg = args.data

    if filepath:
        print(f"\n📄 Dosya Metadata: {filepath}")
        result = analyze_file_safe(filepath)
        if result.get('success'):
            r = result
            print(f"   📝 Dosya: {r.get('filename', 'Bilinmiyor')}")
            print(f"   💾 Boyut: {r.get('size', 'Biliniyor')} bytes")
            print(f"   📅 Oluşturulma: {r.get('created', 'Biliniyor')}")
            print(f"   🔄 Değişiklik: {r.get('modified', 'Biliniyor')}")
            print(f"   👁️  Erişim: {r.get('accessed', 'Biliniyor')}")
            print(f"   🔐 İzinler: {r.get('permissions', 'Biliniyor')}")
        else:
            print(f"   ❌ Hata: {result.get('error', 'Bilinmeyen')}")

    elif data_arg:
        print(f"\n📊 JSON Verisi Analizi:")
        result = analyze_json_safe(data_arg)
        if result.get('success'):
            r = result
            print(f"   🔢 Toplam Anahtar: {r.get('num_keys', 0)}")
            if r.get('has_timestamps'):
                print(f"   ⏰ Zaman Anahtarları: {', '.join(r.get('timestamp_keys', []))}")
            if r.get('timestamp_info'):
                for k, v in r.get('timestamp_info', {}).items():
                    print(f"      {k}: {v}")
            print(f"   📋 Anahtarlar: {', '.join(r.get('keys', [])[:10])}")
            if len(r.get('keys', [])) > 10:
                print(f"            ... ve {len(r.get('keys', [])) - 10} daha fazla")
        else:
            print(f"   ❌ Hata: {result.get('error', 'Bilinmeyen')}")

    else:
        print(f"\n📝 Kullanım: python3 main.py metadata -d 'JSON_VERİ'")
        print("   veya: python3 main.py metadata DosyaYolu")


def cmd_similar(args):
    """Similar komutunu handle et - benzer isim arama."""
    term = args.term
    search_type = args.type

    print(f"\n🔍 Benzer {search_type} arama: '{term}'")

    result = get_similar_names(term, search_type)
    if result.get('error'):
        print(f"   ❌ Hata: {result['error']}")
        return

    similar = result.get('similar', [])
    orig = result.get('original', term)

    if search_type == 'username':
        print(f"   1. {orig} (orijinal)")
        for i, name in enumerate(similar[1:6], 2):
            print(f"   {i}. {name}")

    elif search_type == 'email':
        print(f"   1. {orig} (orijinal)")
        for i, name in enumerate(similar[1:6], 2):
            print(f"   {i}. {name}")

    elif search_type == 'phone':
        print(f"   1. {orig} (orijinal)")
        for i, name in enumerate(similar[1:5], 2):
            print(f"   {i}. {name}")

    print(f"   ... toplam {len(similar)} benzer seçenek")


# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

def main():
    """OpenIntel'in ana giriş noktası."""
    print_banner()

    parser = setup_arg_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    # Komutları eşleştir
    handlers = {
        'ip': cmd_ip,
        'phone': cmd_phone,
        'image': cmd_image,
        'email': cmd_email,
        'email-platform': cmd_email_platform,
        'phone-platform': cmd_phone_platform,
        'network': cmd_network,
        'metadata': cmd_metadata,
        'similar': cmd_similar,
    }

    if args.command in handlers:
        try:
            handlers[args.command](args)
        except KeyboardInterrupt:
            print("\n\n⚠️  Kullanıcı tarafından durduruldu")
        except Exception as e:
            print(f"\n❌ Kritik hata: {str(e)[:100]}")
            import traceback
            traceback.print_exc()
    else:
        parser.print_help()


if __name__ == '__main__':
    main()