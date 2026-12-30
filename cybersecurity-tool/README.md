<img src="assets/icon.svg" width="64" height="64" alt="">

# OpenIntel - Advanced OSINT Toolkit
# Kapsamlı OSINT ve veri topluğu araç seti

**🌐 Website**: https://github.com/your-username/openintel  
**📦 Version**: 2.0.0  
**🐧 Platform**: Linux-compatible (Kali Linux, Ubuntu, Debian, Arch, Parrot OS)  
**💻 Also works**: Windows, macOS via Python 3  

---

## ⚠️ LEGAL & ETHICAL NOTICE

**⚠️ Yasal ve Etik Uyarı**

Bu araç **sadece eğitim ve yetkili test amaçlı**dir. Sistemler veya kişiler üzerinde yetkisiz kullanım yasadışı olabilir ve yerel, bölgesel veya federal kanunlara aykırı olabilir.

**Sadece şu amaçlar için kullanın:**
- Güç araştırması ve eğitim
- Yetkili penetrasyon testleri
- kendi sistem ve cihazlarınız
- CTF (Capture The Flag) challenge'ları

---

## 📦 Installation

### Kali Linux / Debian/Ubuntu üzerinde:

```bash
# Projeyi klonlayın veya kopyalayın
git clone https://github.com/your-username/openintel.git
cd openintel

# Bağımlılıkları yükleyin
pip3 install pillow  # RESIM EXIF çıkarımları için

# Ya da tüm gereksinimleri bir defada yükleyin
pip3 install -r requirements.txt
```

### Diğer Linux Dağıtımları:

```bash
# Arch Linux
sudo pacman -S python-pillow

# Fedora
dnf install python3-pillow

# Genel (pip ile)
pip3 install pillow
```

### Windows / macOS:

```bash
pip3 install pillow
```

---

## 🛠️ Kullanılabilir Komutlar

OpenIntel 10 güçlü OSINT modülü sunar:

### 1. **IP Inteligence** (`ip`)
- IP adresi için hostname ve temel bilgi getirir
- Public IP adresini belirler
- Basic WHOIS lookup destekler

```bash
python3 -m cyber_tool.main ip 8.8.8.8
```

### 2. **Telefon Numarası Analizi** (`phone`)
- Telefon numarası formatını validate eder
- Ülkeler codes'ını tespit eder (ABD, UK, India vb.)

```bash
python3 -m cyber_tool.main phone +1234567890
```

### 3. **Resim EXIF Çıkarımları** (`image`) 🆕
- Resimlerden EXIF meta verilerini çıkarır
- **Resimlerden konum bulma** GPS koordinatları ile
- Kamera marka/model bilgisi
- Seçim tarihi/zamanı
- Google Maps bağlantıları GPS konumları için

```bash
python3 -m cyber_tool.main image photo.jpg
```

**Resim Konum Örneği:**
```
📍 GPS Koordinatları: 37.7749, -122.4194
   (Google Maps: https://maps.google.com/?q=37.7749,-122.4194)

📅 Seçim Zamanı: 2024:06:15 10:30:22

📷 Kamera: Apple iPhone 13 Pro
```

### 4. **Eposta Platform Takibi** (`email`)
- Eposta validate eder ve format analizi yapar
- Gmail/Google domain tespiti
- Platform tespiti (Yahoo, Outlook, ProtonMail vb.)
- Nokta, + aliasing, alt çizgi, tire kontrolü

```bash
python3 -m cyber_tool.main email user@gmail.com
```

### 5. **Telefon Carrier Tespiti** (`phone-platform`)
- Telefon numarası carrier/region tespiti
- Numara pattern'lerine göre region detection
- Geçerlilik kontrolü

```bash
python3 -m cyber_tool.main phone-platform +14155552671
```

### 6. **IP Konumu** (`loc-ip`)
- IP adresleri için geolocation
- Şehir, bölge, ülke tespiti
- ISP/organization identification

```bash
python3 -m cyber_tool.main loc-ip 8.8.8.8
```

### 7. **Telefon Konumu** (`loc-phone`)
- Telefon numaraları için ülke-level konum

```bash
python3 -m cyber_tool.main loc-phone +442079460958
```

### 8. **Network Port Tarama** (`network`)
- TCP connect scan (eşzamanlı)
- Konfigürable port aralığı, worker thread'ler ve timeout
- Hedef host üzerinde açık portları detect eder

```bash
python3 -m cyber_tool.main network example.com 1 100
```

### 9. **Metadata Analizi** (`metadata`)
- Dosya sistemi metadata'sı (boyut, zamanlar, izinler)
- JSON yapısı analizi (anahtarlar, zaman damgalı tespit)
- Temel metin verisi analizi

```bash
python3 -m cyber_tool.main metadata myfile.txt
# Ya da: python3 -m cyber_tool.main metadata -d '{"name":"test","date":"2024"}'
```

### 10. **Gmail/Email Analizi** (`gmail`)
- Complete email analysis (email komutuna dahil)
- Geriye uyumluluk için korunmuştur

```bash
python3 -m cyber_tool.main gmail user@gmail.com
```

---

## 📁 Proje Yapısı

```
openintel/
├── README.md              # Bu dosya (İngilizce/Türkçe)
├── assets/
│   └── icon.svg           # Proje ikonu
├── cyber_tool/
│   ├── __init__.py        # Paket init, version 2.0.0
│   ├── main.py            # CLI giriş noktası, 10 subcommand
│   ├── ip_scanner.py      # IP bilgi & hostname
│   ├── phone_scanner.py   # Telefon validate
│   ├── location_finder.py # IP/phone geolocation
│   ├── gmail_scanner.py   # Eposta analysis
│   ├── metadata_analyzer.py # Dosya/JSON metadata
│   ├── network_scanner.py # Port scanning
│   ├── image_extractor.py # **YENİ: Resim EXIF/GPS çıkarma**
│   └── openintel.py       # Modül metadata
└── requirements.txt       # Bağımlılık listesi
```

---

## 💡 Kullanım Örnekleri

### **Fotoğraftan Konum Bulma**

```bash
# Bir resimden EXIF verisi ve GPS konumunu çıkarın
python3 -m cyber_tool.main image vacation.jpg

# Çıktı might show:
# 📍 GPS Koordinatları: 34.0522, -118.2437
#   (Google Maps: https://maps.google.com/?q=34.0522,-118.2437)
#
# 📅 Seçim Zamanı: 2024:06:15 10:30:00
#
# 📷 Kamera: Samsung SM-G991U
```

### **Eposta Platform Takibi**

```bash
# Bir eposta adresi için platform ve format analizi
python3 -m cyber_tool.main email john.doe@gmail.com

# Çıktı:
# 📧 Eposta Platform Analizi: john.doe@gmail.com
#
# Geçerli: ✅
# Domain: gmail.com
# Kullanıcı Adı: john.doe
# Gmail/Google: True
# Platform: Google Workspace / Gmail
#
# Format Detayları:
#    Nokta (.): True
#    + aliasing: False
```

### **Telefon Carrier Detection**

```bash
# Bir telefon numarası için carrier ve region tespiti
python3 -m cyber_tool.main phone-platform +14155552671

# Çıktı:
# 📱 Telefon Platform Analizi: +14155552671
#
# Geçerli: True
# TemizDigits: 14155552671
# Ülke/Kodu: ABD/Kanada
# Tespit Edilen Platform:
#    📞 North American Numbering Plan (ABD/Kanada)
```

### **IP ISP ve ASN Tespiti**

```bash
# Bir IP adresinin ISP ve ASN bilgisini alın
python3 -m cyber_tool.main ip 8.8.8.8

# Çıktı:
# 🔍 IP Inteligence: 8.8.8.8
# Hostname: google-public-dns-a.google.com
#
# 📡 ISP: Google LLC
# 🏷️  ASN: AS15169
# 🌍 Ülke: ABD
```

### **Benzer Kullanıcı Adı/Eposta Arama**

```bash
# Belirtilen kullanıcı adı veya eposta ile benzer hesapları bulun
python3 -m cyber_tool.main similar john --type username

# Çıktı:
# 🔍 Benzer username arama: 'john'
#
# 1. john (orijinal)
# 2. john1 (numara eklendi)
# 3. john.1 (nokta eklendi)
# 4. john@example.com (eposta formatı)
# 5. john (küçük harf versiyonu)
# 6. JOHN (büyük harf versiyonu)

python3 -m cyber_tool.main similar john.doe@gmail.com --type email

# Çıktı:
# 🔍 Benzer email arama: 'john.doe@gmail.com'
#
# 1. john.doe@gmail.com (orijinal)
# 2. john.gmail.com (domain switch)
# 3. john1@gmail.com (numara eklendi)
# 4. john.differentdomain.com (farklı TLD)
# 5. john.doe-at-gmail.com (metin formatı)
```

---

## 🐧 Kali Linux Uyumluluğu

✅ Kali Linux üzerinde tamamen test edilmiş ve çalışıyor  
✅ Kurulum: `pip3 install pillow`  
✅ Çalıştırma: `python3 -m cyber_tool.main --command args`  
✅ Tüm 10 komut CLI'den mevcut  
✅ Sistem "Linux" olarak tespit edilir  
✅ Debian/Ubuntu/Arch uyumlu  

### Kali Linux üzerinde Kurulum:

```bash
# Sistem güncelleme
sudo apt update && sudo apt upgrade -y

# Python ve pip eğer yoksa yükleyin
sudo apt install python3 python3-pip -y

# OpenIntel bağımlılıkları
pip3 install pillow

# OpenIntel'i çalıştırın
python3 -m cyber_tool.main --help
```

### Kali Linux için Kalıcılık:

Kali üzerinde kalıcı erişim için:

1. **PATH'a ekleme**: `export PATH=$PATH:/path/to/openintel`
2. **Alias oluştur**: `alias openintel='python3 /path/to/cyber_tool/main.py'`
3. ** masa başlatıcı kısayolu**: Sağ tık → Oluştur → Kısayol → Komut: `python3 /path/to/cyber_tool/main.py`
4. **Başlatma klasörüne ekleme**: `/etc/xdg/lxsession/Lightweight/autostart`'e ekle

### Kali Linux Terminale Öneriler:

- OpenIntel, Kali Linux terminalında en iyi çalışır
- Dosya yolları için `tab` tamamlamayı kullanın
- Çıktıyı başka araçlarla pipelayın: `python3 -m cyber_tool.main image photo.jpg | grep GPS`
- Diğer Linux araçlarıyla birleştirin: `cat photo.jpg | python3 -m cyber_tool.main image -`

---

## 🔧 Gereklilikler

### Python Bağımlılıkları (pip3 ile):

```bash
pip3 install pillow        # PIL/Pillow - RESIM EXIF çıkarımları için
# Aşağıdaki modüller ekstra install gerekmeden çalışır:
# - IP taraması (built-in socket)
# - Telefon validate (built-in re)
# - Eposta analysis (built-in re, json)
# - Dosya metadata (built-in os)
# - JSON analysis (built-in json)
# - Port scanning (built-in socket, concurrent.futures)
```

### Sistem Bağımlılıkları (Kali/Debian):

```bash
sudo apt install python3-full  # Tam Python standard library
```

---

## 📸 Resim EXIF Konum Çıkarımının Çalışma Mantığı

Telefonlar veya dijital fotograflarda çekilen resimler genellikle 
EXIF (Exchangeable Image File Format) verileri gömer. Bu veri, 
resmin çekildiği yerle ilgili bilgiler içerebilir:

1. **GPS Koordinatları** - Resmin çekildiği lat/lon bilgisi
2. **Timestamp** - Resmin alındığı tarih ve zaman
3. **Camera Make/Model** - Cihaz bilgisi
4. **Image Ayarları** - Opening, shutter speed, ISO vb.

OpenIntel'in `image` komutu bu veriyi:

- EXIF IFD (Image File Directory)'dan GPS koordinatlarını parse eder
- GPS koordinatlarını ondalık derece formata çevirir
- Kolay görselleştirme için Google Maps linkleri sağlar
- Forensic analitik için kamera bilgilerini gösterir
- Farklı resim formatlarını (JPEG, TIFF vb.) işler

**Önemli**: Tüm resimlerde GPS verisi bulunmaz. Bu, şuya bağlıdır:
- Cihazın GPS'in etkin olduğu
- Photo uygulamasının konum verilerini kaydettiği
- Formatın EXIF GPS etiketlerini destekleyip desteklemediği

---

## 📞 Telefon Numarası Format Desteği

OpenIntel çeşitli formatlarda telefon numarası analizi destekler:

| Format Örneği | Açıklama |
|--------------|----------|
| `+14155552671` | E.164 uluslararası format (önerilen) |
| `14155552671` | AB/Kanada without country code |
| `+442079460958` | UK formatı |
| `+919876543210` | India formatı |
| `(415) 555-2671` | US formatı with parentheses |

Araç, sayısal karakterleri otomatik olarak normalize eder (noktalı, tire, parantez gibi non-digit karakterleri kaldırarak).

---

## 🛡️ Gizlilik & Veri Koruması

### OpenIntel Yapmıyor:

- ✅ Kullanıcı girişinden kişisel veriyi toplamaz
- ✅ Varsayılan olarak dış API çağrıları yapmaz (IP lookup pínç dışı)
- ✅ Tüm analiz, sağlanan giriş üzerine yapılır
- ✏️ Veri kaybı veya kalıcı toplama yok

### Bilmeniz gerekenler:

- ⚠️ GPS veri olan fotoğraflar konumları açıkça ortaya çıkarabilir
- ⚠️ Email domain'leri kullanılan hizmetleri gösterir
- ⚠️ Telefon numaralar coğrafya bölgelerini gösterir
- ⚠️ Her zaman kişisel veriyle sorumlu olun

---

## 📜 Lisans

Bu proje **MIT Lisansı** altında lisanslanmıştır.

```
MIT License

Copyright (c) 2024 DeepAI Code

İzin vermek, bu yazılım ve ilgili belgeleri kopyalamak, değiştirmek,
birleştirmek, yayınlamak, dağıtmak, alt lisans vermek ve/veya satmak,
bu yazılımın kopyalarınıyle tanıştırmak için verilebilir.

Yukarıdaki tel ve bu izin bildirimi, yazılımın tüm kopyalarında veya
bölümlerinde tutulmalıdır.

BU YAZILIM "OLDİGİ BI ŞEKİLDE" HAZIR BİLGİLERİYLE SAĞLANIYOR.
AÇIK VERİLER, TİCARETE UYGUNLUK, BELİRLİ BİR AMACA UYGUNLUK VE
SATILMA YOK. HERHANGİ BİR VERİLİK, AZİL, KAZA VEYA BAĞLANTI
SOYULU SORUMLULUĞA, AİLE ARAZİ VEYA BAĞLI OLMA DURUMUNDA,
HAKKINDAYA VEA HUKUKI ACIMA, SÖYLEM VEYA BAĞLANTı
DISINDA OLABILECEK HERHANGİ ZARAR VERSİNİR. HAZIR KISMISIN
SORUMULU DEĞİL, SAĞLICI VEA SAĞLICI SORUMULULARININ OLUSTURULMUŞ
OLARAK HAK EDİLMEZ.
```

---

## 🆘 Yardıma İhtiyacın Vardı?

- **Dokümantasyon**: README'yi ve komut `python3 -m cyber_tool.main --help` kontrol edin
- **Sorunlar**: Proje GitHub deposunda issue bildirin
- **Python Hataları**: Python 3.8+ ve pillow'ın yüklü olduğundan emin olun
- **Kali Özel**: `sudo apt install python3-pillow` pip başarısız olursa

---

**🛡️ OpenIntel - Yetkili İçin Zeka**

*DeepAI Code ile oluşturulmuş - Linux-first OSINT yöntemi*
