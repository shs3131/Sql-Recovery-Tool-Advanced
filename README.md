# SQL Recovery Tool 

Bozulmuş veya hasar görmüş SQLite veritabanları için geliştirilmiş,
özelleştirilebilir ve detaylı bir kurtarma aracıdır.
Öğrenme ve deney amaçlı hazırlanmıştır.

---

## Özellikler

- **Toplu Kurtarma (Batch Recovery)**  
  Büyük veri setlerini hızlı taşır, hatalı satırları tek tek yeniden denenir.

- **Bütünlük Kontrolü (Integrity Checking)**  
  Kaynak ve hedef veritabanlarının sağlamlığı kontrol edilir.

- **Şema Kurtarma (Schema Recovery)**  
  Tablolar, indexler, trigger’lar ve view’lar yeniden oluşturulur.

- **Yapılandırılabilir Ayarlar**  
  Özellikler ihtiyaca göre açılıp kapatılabilir.

- **Detaylı Loglama**  
  Zaman damgalı kurtarma logları oluşturur.

- **Optimizasyon**  
  WAL modu, bellek ayarları ve VACUUM desteği.

---

## Yapılandırma

En üst kısmındaki ayarları düzenleyin:

```python
ENABLE_INTEGRITY_CHECK = True
ENABLE_INDEX_RECOVERY = True
ENABLE_TRIGGER_RECOVERY = True
ENABLE_VIEW_RECOVERY = True
ENABLE_VACUUM = True
ENABLE_BACKUP = True
BATCH_SIZE = 5000
```

---

## Kullanım

1. `DB_PATH` değişkenini veritabanı yolunuzla güncelleyin  
2. Kurtarma ayarlarını yapılandırın  
3. Scripti çalıştırın:

```bash
python recovery_tool.py
```

---

## Çıktılar

- `database_storage_FIXED.db`  
  Kurtarılmış veritabanı

- `recovery_log_YYYYMMDD_HHMMSS.txt`  
  Detaylı kurtarma logları

---

## Teknik Detaylar

- Kaynak veritabanına **salt-okunur (read-only)** bağlantı
- Performans için **WAL (Write-Ahead Logging)**
- Batch insert + satır bazlı fallback
- Büyük veritabanları için bellek optimize PRAGMA ayarları

---

## Uyarı

**EĞİTİM AMAÇLIDIR**

- Kurtarma işleminden önce mutlaka yedek alın
- Orijinal veritabanı üzerinde doğrudan test etmeyin
- Veri kurtarma garantisi yoktur
- Kullanım tamamen sizin sorumluluğunuzdadır
- Üretim ortamları için test edilmeden kullanılmamalıdır

---

## Gereksinimler

- Python 3.6+
- sqlite3 (Python ile birlikte gelir)

---

## Not

Bu bir öğrenme projesidir.  
Kritik veriler için profesyonel veritabanı kurtarma servisleri önerilir.

---

# English

## SQL Recovery Tool – Advanced SQLite Recovery

An advanced and configurable SQLite database recovery tool designed
for corrupted or damaged databases.
Built for learning and experimentation purposes.

---

## Features

- **Batch Recovery** with retry for failed rows
- **Integrity Checks** for source and destination databases
- **Schema Recovery** (tables, indexes, triggers, views)
- **Configurable Options**
- **Detailed Logging**
- **Performance Optimization** (WAL, memory tuning, VACUUM)

---

## Configuration

Edit the options at the top of the script:

```python
ENABLE_INTEGRITY_CHECK = True
ENABLE_INDEX_RECOVERY = True
ENABLE_TRIGGER_RECOVERY = True
ENABLE_VIEW_RECOVERY = True
ENABLE_VACUUM = True
ENABLE_BACKUP = True
BATCH_SIZE = 5000
```

---

## Usage

1. Update the `DB_PATH` variable  
2. Configure recovery options  
3. Run the script:

```bash
python recovery_tool.py
```

---

## Output

- `database_storage_FIXED.db` – Recovered database  
- `recovery_log_YYYYMMDD_HHMMSS.txt` – Detailed recovery logs

---

## Disclaimer

**FOR EDUCATIONAL PURPOSES ONLY**

- Always backup your database before recovery
- Test only on copies
- No recovery guarantee
- Use at your own risk
- Not intended for production use without proper testing

---

## Requirements

- Python 3.6+
- sqlite3 (built-in)
