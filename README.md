# Hastane Otomasyon — Modül 4

MHRS ders projesi için Streamlit ve n8n üzerinden çalışan **demo randevu alma/iptal** uygulaması. İlk üç çekirdek görevi kapsar. Gerçek MHRS bağlantısı veya gerçek hasta kaydı yoktur.

## Çalışma akışı

```mermaid
flowchart LR
    S[Streamlit sohbet] --> W[n8n webhook]
    C[n8n sohbet] --> N[Mesajı normalleştir]
    W --> N
    N --> A[Python demo randevu servisi]
    A --> D[(SQLite)]
    A --> R[Sohbet yanıtı]
```

| Çekirdek görev | Dosya |
| --- | --- |
| 1: Streamlit mesajlaşma ekranı | `app.py` |
| 2: Randevu alma / iptal niyeti | `mhrs/parser.py` |
| 3: Bölüm, tarih-saat ve kayıt işlemi | `mhrs/parser.py`, `mhrs/service.py` |

## Docker ile başlatma

Gerekenler: Docker Desktop ve `http://localhost:5678` adresinde çalışan n8n. Mevcut n8n konteyneri bu compose dosyası tarafından yönetilmez.

```bash
git clone https://github.com/Hypercan/hastane_otomasyon.git
cd hastane_otomasyon
docker compose -p mhrs-modul4 up -d --build
```

İlk kurulumda `n8n/Hastane_ChatBot_Modul4.json` dosyasını n8n'e içe aktarın ve akışı yayımlayın. Yerel kurulumda akış MCP ile düzenlenmiştir. n8n HTTP düğümü servise `http://host.docker.internal:8000/v1/chat` üzerinden erişir. Docker Desktop bunu destekler; Linux'ta n8n konteynerine ayrıca `host.docker.internal:host-gateway` eşlemesi gerekir.

Sohbet ekranı: <http://localhost:8501>. API sağlık kontrolü: <http://localhost:8000/health>.

## Örnek konuşma

1. `Yarın saat 14:00 için Dahiliye randevusu almak istiyorum.`
2. Yanıtta dönen kayıt numarasını kullanın: `MHRS-XXXXXXXXXXXX numaralı randevumu iptal et.`
3. Aynı sohbet içinde `Yarın 14:00 Dahiliye randevumu iptal et` de kullanılabilir.

Bölüm takma adları: Dahiliye/İç Hastalıkları, Dermatoloji/Cildiye, KBB/Kulak Burun Boğaz, Göz, Ortopedi, Kardiyoloji, Çocuk Sağlığı/Pediatri, Nöroloji, Üroloji, Kadın Doğum, Psikiyatri.

Tarih: `bugün`, `yarın`, `öbür gün`, `10.12.2026`, `10/12/2026`, `2026-12-10`, `10 Aralık 2026`. Saat: `14:00`, `14.00`, `saat 14`, `14'te`. Saatler Türkiye saatidir. Demo kontenjanları 09:00–16:30 ve 30 dakika aralıklıdır.

Bu sürüm kurallı bir ayrıştırıcı kullanır. Desteklenmeyen ifadeler, birden fazla bölüm/saat veya eksik alanlar işlem yapmadan reddedilir. Çok turlu eksik bilgi toplama, 24 saat hatırlatma ve Evet/Hayır teyidi bonus olarak bırakılmıştır.

## API sözleşmesi

`POST /v1/chat` veya n8n `POST /webhook/mhrs-modul4-chat`:

```json
{"message":"Yarın saat 14:00 için Dahiliye randevusu almak istiyorum.","session_id":"demo-session-123"}
```

Yanıt alanları: `code`, `output`, `demo`, `slots`, `appointment`. İş sonucu kodları: `booked`, `cancelled`, `already_exists`, `already_cancelled`, `slot_taken`, `not_found`, `invalid_input`, `missing_fields`, `past_datetime`, `outside_hours`, `conflicting_fields`, `unsupported_intent`. İş sonucu HTTP 200; bozuk gövde HTTP 400; servis hatası HTTP 500.

`session_id` 8–128 karakter, harf/rakam/alt çizgi/tire içerir ve her kullanıcı oturumu için farklı olmalıdır. Bir oturum başka oturumun kaydını iptal edemez. Bu mekanizma yerel demo kapsamı sağlar; gerçek hasta oturumu veya kimlik doğrulaması değildir.

## Yerel Python çalıştırma ve test

Python 3.12 önerilir. Çekirdek/API standart kütüphaneyle çalışır; Streamlit için bağımlılık gerekir.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m mhrs.api
```

Ayrı terminalde `streamlit run app.py`. n8n olmadan geliştirme için `MHRS_CHAT_URL=http://localhost:8000/v1/chat streamlit run app.py` kullanılabilir. Varsayılan ekran n8n üzerinden çalışır.

Veritabanı `MHRS_DB_PATH` ile ayarlanır. Docker volume `mhrs-modul4_appointments` yeniden başlatmada kalır. `docker compose down` veriyi silmez; `down -v` veriyi siler.

## Ekip devri

- [Analiz ve adım adım plan](docs/ANALIZ_VE_PLAN.md)
- [Üç bağımsız bonus görevi](docs/BONUS_GOREVLER.md)
- [Doğrulama raporu](docs/DOGRULAMA.md)
- [Sunum günü için 3 dakikalık canlı demo](docs/SUNUM_DEMOSU.md)
- [Arkadaşlar için kurulum ve katkı rehberi](docs/EKIP_KATKI_REHBERI.md)
- [Kalan işler ve kapsam](docs/KALAN_ISLER.md)
- [OpenAI anahtar güvenliği kontrolü](docs/ANAHTAR_GUVENLIGI.md)

Arkadaşlar n8n ve OpenAI anahtarı olmadan şu geliştirme modunu kullanabilir:

```bash
docker compose -p mhrs-modul4 -f compose.yaml -f compose.standalone.yaml up -d --build
```

Normal n8n akışı için tekrar `docker compose -p mhrs-modul4 up -d` çalıştırın.

Gerçek n8n bağlantısında 9 kabul kontrolü: `python3 scripts/demo_check.py`. Bu komut kendisine ait demo randevuyu açıp iptal eder. API'yi doğrudan test etmek için `--url http://localhost:8000/v1/chat` ekleyin.

Git dosyaları ve geçmişinde anahtar desenlerini değer göstermeden taramak için `python3 scripts/check_secrets.py --history`. GitHub Actions testleri ve bu kontrolü her push/pull request'te çalıştırır. Git tarayıcı testi, Git bulunmayan Docker çalışma imajında atlanır; host/CI üzerinde çalışır.

Veritabanı, OAuth bilgileri, API anahtarları ve gerçek hasta verileri Git'e eklenmez. Diğer modüllerin triyaj, doktor takvimi ve yedek liste entegrasyonları bu teslimin kapsamı dışındadır.
