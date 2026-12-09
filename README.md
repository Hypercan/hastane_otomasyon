# Hastane Otomasyon — Gemini ile randevu CRUD

Modül 4 ders projesi. Streamlit sohbeti, n8n Gemini AI Agent ve SQLite tablosu üzerinden demo randevu **oluşturma, listeleme, güncelleme, iptal ve tamamen silme** işlemleri yapar. Gerçek MHRS'ye bağlı değildir.

## Ortak internet bağlantısı

Railway için üç servis ve iki kalıcı disk tanımı hazırdır. **Henüz buluta kurulmadı.** Kurulduğunda ekip parolasıyla herkes aynı tabloyu kullanacak; Mac'in açık kalması gerekmeyecek. [Ortak sunucu ve ekip kullanım rehberi](docs/ORTAK_SUNUCU.md).

## En kolay kullanım

Mac'te proje klasöründeki **Baslat.command** dosyasına çift tıklayın. Docker ve n8n başlar; **http://localhost:8501** açılır. Kapatmak için **Kapat.command** dosyasına çift tıklayın. Veritabanı ve n8n credential'ları korunur.

İlk kurulum, Gemini anahtarı, terminal komutları ve kapatma: **[Başlat / kapat rehberi](docs/BASLAT_KAPAT.md)**.

## Gemini kurulumu

n8n'de **Hastane ChatBot - Gemini CRUD** akışı hazırdır. Yeni bilgisayarda `n8n/Hastane_ChatBot_Gemini_CRUD.json` dosyasını içe aktarın. **Gemini Chat Model** düğümünde kendi Google Gemini(PaLM) API credential'ınızı seçin ve akışı yayımlayın. API anahtarını kaynak koda veya tarayıcıya koymayın.

System prompt: [n8n/Gemini_System_Prompt.txt](n8n/Gemini_System_Prompt.txt). Mevcut yapı `models/gemini-3.5-flash-lite` kullanır. Yerel bağlantı gerçek API ile doğrulanmıştır; başka hesapta model erişimi ve kota ayrıca doğrulanmalıdır.

## Derste sırayla yazın

1. `Yarın Dahiliye için saat 14:00'e randevu oluştur.`
2. `Randevularımı göster.`
3. `Dahiliye randevumun saatini 15:00 yap.`
4. `Dahiliye randevuma gelemeyeceğim, iptal et.`
5. `İptal ettiklerimi de göster.`
6. `Az önce iptal ettiğim Dahiliye kaydını tablodan tamamen sil.`

Sohbetin altındaki tablo her seferinde gerçek veritabanından okunur. İptal aktif listeden kaldırır; iptal kayıtları kutusu seçilirse tekrar görünür. Tamamen silme satırı veritabanından kaldırır. Birden fazla eşleşme varsa asistan hangi kayıt olduğunu sorar; toplu silme yapmaz. Eksik bilgi varsa kullanıcıya soru sorar.

```mermaid
flowchart LR
    S[Streamlit sohbet] --> W[n8n webhook]
    W --> A[AI Agent]
    G[Gemini modeli] --- A
    M[Sohbet hafızası] --- A
    A --> T[Randevu CRUD aracı]
    T --> P[Python doğrulama servisi]
    P --> D[(SQLite randevu tablosu)]
    D --> V[Streamlit canlı tablo]
```

## Kalıcılık ve demo oturumu

Adres çubuğundaki `?demo=...` aynı demo kayıtlarına geri dönmenizi sağlar; bu adresi paylaşmayın. Yeni sohbet konuşma hafızasını temizler, randevuları silmez. Randevular Docker volume'ünde kalır. Bu yerel demo oturum kimliği gerçek hasta kimlik doğrulaması değildir.

## Docker komutları

Mevcut n8n konteyneri bu compose tarafından yönetilmez. Önce Docker Desktop hazır olmalıdır.

```bash
docker start n8n
docker compose -p mhrs-modul4 up -d --build
```

Durdurmak için:

```bash
docker compose -p mhrs-modul4 stop
docker stop n8n
```

API: <http://localhost:8000/health>. Streamlit: <http://localhost:8501>. AI sohbet webhook: `POST http://localhost:5678/webhook/mhrs-modul4-gemini`.

## API sözleşmesi

`POST /v1/commands`:

```json
{
  "session_id": "demo-owner-123",
  "command": {
    "action": "create",
    "department": "Dahiliye",
    "date": "2099-12-20",
    "time": "14:00"
  }
}
```

`action`: `create`, `list`, `update`, `cancel`, `delete`. Hedef: `appointment_id` veya `department`/`date`/`time` filtreleri. `update` için `changes: {"time":"15:00"}`; iptal kayıtlarını listelemek için `include_cancelled:true`. Birden fazla eşleşmede `ambiguous_target`; hiçbir satır değişmez. Oturum sahibi modelin doldurduğu parametre değildir, n8n aracı tarafından sabit bağlanır. Değişimlerde tarih/saat, çalışma saatleri, bölüm ve kontenjan tekrar doğrulanır.

Yanıt: `code`, `output`, `appointment`, `appointments`, `demo`. Tüm kayıtlar sentetiktir; gerçek hasta bilgisi girmeyin.

## Test

Python 3.12 ve bağımlılıklarla:

```bash
pip install -r requirements.txt
python -m unittest discover -s tests -v
python scripts/check_secrets.py --history
```

Docker testleri:

```bash
docker compose -p mhrs-modul4 exec -T api python -m unittest discover -s tests -v
```

Gerçek Gemini CRUD testi (internet/API kotası kullanır, kendi kayıtlarını temizler):

```bash
python3 scripts/ai_crud_check.py
```

Git gerektiren anahtar tarayıcı testi Docker çalışma imajında atlanır; host/CI üzerinde çalışır. GitHub Actions bütün otomatik paketi ve Git geçmişi taramasını çalıştırır.

## Anahtarsız eski demo

Kenar çubuğundaki **Temel demo (anahtarsız)**, eski tek mesajlı kurallı alma/iptal akışını kullanır. AI değildir. `n8n/Hastane_ChatBot_Modul4.json` eski akışın dışa aktarımıdır. `compose.standalone.yaml` bu eski modu API'ye doğrudan bağlar; Gemini'nin yerine geçmez.

## Ekip belgeleri

- [Canlı sunum](docs/SUNUM_DEMOSU.md)
- [Ekip katkısı](docs/EKIP_KATKI_REHBERI.md)
- [Kalan işler](docs/KALAN_ISLER.md)
- [Bonus görevleri](docs/BONUS_GOREVLER.md)
- [Doğrulama geçmişi](docs/DOGRULAMA.md)
- [Anahtar güvenliği](docs/ANAHTAR_GUVENLIGI.md)

İlk üç çekirdek görevin üzerine kullanıcı isteğiyle Gemini, CRUD ve temel çok turlu bilgi toplama eklendi. 24 saat hatırlatma ve Evet/Hayır teyidi henüz uygulanmadı. Diğer ekiplerin gerçek veri/takvim/yardımcı modülleri bağlı değildir.
