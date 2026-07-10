# Notbook — AI Bellek Sistemi

Python (FastAPI) tabanlı, yerel çalışan bir bilgi/bellek deposu. Claude Code gibi bir AI asistanının istediği zaman bilgi ekleyip istediği zaman bilgi çekebilmesi için basit bir REST API ve görsel bir web dashboard sunar.

## Özellikler

- 🧠 SQLite tabanlı kalıcı depolama (`memory.db`)
- 📄 Her kayıt aynı zamanda `kayitlar/` klasöründe insan tarafından okunabilir bir `.txt` dosyası olarak da tutulur (hesap/bulut bağımlılığı olmadan yerel yedek)
- 🌐 REST API: ekleme, listeleme, arama, güncelleme, silme
- 🎨 Koyu temalı, animasyonlu web dashboard (kart görünümü, arama, kategori filtresi)
- ⚙️ Kurulum ve bağımlılık gerektirmeyen tek dosyalık başlatma (`start.bat`)

> Not: `memory.db` ve `kayitlar/` klasörü kişisel veri içerdiği için bu repoya dahil edilmemiştir (`.gitignore`).

## Kurulum

```bash
pip install -r requirements.txt
```

## Çalıştırma

```bash
python backend/main.py
```

veya Windows'ta `start.bat` dosyasına çift tıkla.

Sunucu ayağa kalktığında tarayıcıda **http://127.0.0.1:8000** adresini aç.

## API Uç Noktaları

| Yöntem | Yol | Açıklama |
|---|---|---|
| `GET` | `/api/memories` | Tüm kayıtları listele (`?category=` ile filtrelenebilir) |
| `GET` | `/api/memories/search?q=...` | Başlık/içerik/etiketlerde arama yap |
| `GET` | `/api/memories/{id}` | Tekil kayıt getir |
| `POST` | `/api/memories` | Yeni kayıt ekle (`title`, `content`, `tags`, `category`) |
| `PUT` | `/api/memories/{id}` | Kaydı güncelle |
| `DELETE` | `/api/memories/{id}` | Kaydı sil |

### Örnek: Kayıt Ekleme

```bash
curl -X POST http://127.0.0.1:8000/api/memories \
  -H "Content-Type: application/json" \
  -d '{"title":"örnek başlık","content":"örnek içerik","tags":"etiket1,etiket2","category":"proje"}'
```

## Proje Yapısı

```
Notbook/
  backend/
    main.py        # FastAPI uygulaması ve API uç noktaları
    database.py    # SQLite işlemleri + .txt yedekleme
  frontend/
    index.html
    style.css
    script.js
  requirements.txt
  start.bat
```

## Teknoloji

- Backend: Python, FastAPI, SQLite
- Frontend: Vanilla HTML/CSS/JS (build adımı yok)
