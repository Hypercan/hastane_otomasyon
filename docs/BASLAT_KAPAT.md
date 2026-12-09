# Başlatma, Gemini anahtarı ve kapatma

**Yeni Windows/macOS/Linux kurulumu için [README'deki güncel adımları](../README.md#1-bilgisayarı-hazırla) kullanın.** Yeni düzen üç servisi aynı Docker ağında başlatır. Aşağıdaki ayrı `n8n` konteyneri komutları önceki kurulum içindir; yeni düzenle karıştırmayın. Güncel `Baslat.command` ve `Kapat.command` her iki düzeni de destekler.

## Bu bilgisayarda her kullanım

1. Proje klasöründeki **Baslat.command** dosyasına çift tıkla. Docker Desktop, n8n ve uygulama servislerini açar. İlk çalıştırmada internet ve imaj kurulumu birkaç dakika sürebilir.
2. Tarayıcıda **http://localhost:8501** açılır.
3. Sohbet modunda **Gemini AI** seç. Gemini credential'ı daha önce eklenmiş ve akış yayımlanmış olmalı.

macOS dosyayı çalıştırmana izin vermiyorsa Terminal'de aşağıdaki manuel komutları kullan; güvenlik uyarısını aşman gerekmez.

## Gemini anahtarını bir kere ekle

1. [Google AI Studio API Keys](https://aistudio.google.com/apikey) ekranından anahtarını al. Sohbete veya GitHub'a yapıştırma.
2. [Hazır Gemini CRUD akışını](http://localhost:5678/workflow/UQm3S7DGc8SWgdq4) aç.
3. **Gemini Chat Model** düğümüne çift tıkla.
4. Credential alanında **Create new → Google Gemini(PaLM) API** seç.
5. API Key alanına anahtarını gir ve Save yap. Varsayılan host `https://generativelanguage.googleapis.com` olmalı.
6. Credential bağlantısı başarılıysa akışı Save ve **Publish** yap. Düğümde seçili model hesabında yoksa erişebildiğin, araç çağrısını destekleyen Gemini modeli seçilmeli.

Bu bilgisayarda Gemini credential eklendi, `models/gemini-3.5-flash-lite` ile gerçek CRUD işlemleri test edildi ve akış yayımlandı. Yeni bir hesap veya bilgisayarda erişim/kota tekrar kontrol edilmelidir. System prompt, hafıza ve CRUD aracı önceden hazırdır. OpenAI düğümü bu akışta bulunmaz.

Kaynaklar: [n8n Gemini credential belgesi](https://docs.n8n.io/integrations/builtin/credentials/googleai/), [Google model kataloğu](https://aistudio.google.com/docs/models).

## Derste dene

Sırayla aynı sohbet içinde yaz:

1. `Yarın Dahiliye için saat 14:00'e randevu oluştur.`
2. `Randevularımı göster.`
3. `Dahiliye randevumun saatini 15:00 yap.`
4. `Dahiliye randevumu iptal et.`
5. `İptal ettiklerimi de göster.`
6. `Az önce iptal ettiğim Dahiliye kaydını tamamen sil.`

Tablo doğrudan SQLite'tan okunur. İptal aktif listeden kaldırır; **İptal edilen kayıtları da göster** seçilirse iptal satırı görünür. Tamamen silme satırı veritabanından kaldırır. Birden fazla kayıt varsa hangisinin değişeceğini asistanın sorusuna cevaplayarak seç.

Adres çubuğundaki `?demo=...` alanı aynı demo kayıtlarına dönmeni sağlar. Bu adresi yer işareti yapabilirsin; başka birine gönderme. Bu bir ders demosudur, gerçek hasta kimlik doğrulaması değildir. **Yeni sohbet başlat** konuşmayı temizler, randevuları silmez.

## Kapatma

1. Tarayıcı sekmesini kapat.
2. Proje klasöründeki **Kapat.command** dosyasına çift tıkla.

Bu komut uygulamanın API/Streamlit servislerini ve `n8n` konteynerini durdurur. Randevu veritabanı ve credential'lar silinmez. İstersen sonrasında Docker Desktop'tan Quit yapabilirsin. Aynı n8n içindeki diğer akışlar da n8n durduğu sürece çalışmaz.

## Terminal ile aynı işlemler

İlk önce proje klasörüne geç. Bu bilgisayarda:

```bash
cd /Users/interaktifcan/Documents/Codex/2026-12-09/codex-mcp-add-n8n-url-http/outputs/hastane_otomasyon
```

Başlat:

```bash
open -a Docker
docker start n8n
docker compose -p mhrs-modul4 up -d --build
open http://localhost:8501
```

Docker Desktop'ın hazır olmasını bekledikten sonra docker komutlarını çalıştır.

Kapat:

```bash
docker compose -p mhrs-modul4 stop
docker stop n8n
```

Verileri korumak istiyorsan volume silme komutları kullanma. Normal kapatmak için yalnızca `stop` yeterli.

## Tamamen yeni bilgisayarda ilk kurulum

Docker Desktop ve Git kurulduktan sonra:

```bash
git clone https://github.com/Hypercan/hastane_otomasyon.git
cd hastane_otomasyon
docker run -d --name n8n --restart unless-stopped -p 127.0.0.1:5678:5678 -v n8n_data:/home/node/.n8n n8nio/n8n:2.42.4
docker compose -p mhrs-modul4 up -d --build
```

`http://localhost:5678` adresinde kendi n8n hesabını oluştur. `n8n/Hastane_ChatBot_Gemini_CRUD.json` dosyasını workflow olarak içe aktar. Yukarıdaki Gemini credential adımlarını uygula ve Publish yap. Yeni bilgisayarda workflow kimliği farklı olur; listedeki **Hastane ChatBot - Gemini CRUD** akışını seç.

Gemini AI sohbeti internet ve çalışan API kotası gerektirir. **Temel demo (anahtarsız)** önceki kurallı alma/iptal modudur; AI CRUD'un yerine geçtiği iddia edilmez.
