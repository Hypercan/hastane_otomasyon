# 🏥 Hastane Otomasyonu | Modül 4

**Yapay zekâ destekli randevu asistanı**

[![Otomatik testler](https://github.com/Hypercan/hastane_otomasyon/actions/workflows/tests.yml/badge.svg)](https://github.com/Hypercan/hastane_otomasyon/actions/workflows/tests.yml)

Üniversite projesi kapsamında geliştirilen Türkçe randevu yönetim sistemi. Gemini, doğal dildeki istekleri anlayarak n8n üzerinden Python API'yi çağırır. Randevular SQLite'ta saklanır ve Streamlit panelinde anında görüntülenir.

`Python 3.12` · `Streamlit` · `Gemini AI` · `n8n` · `SQLite` · `Docker Compose`

[Kurulum rehberi](docs/KURULUM.md) · [Canlı sunum senaryosu](docs/SUNUM_DEMOSU.md) · [Ekip katkı rehberi](docs/EKIP_KATKI_REHBERI.md)

## Özellikler

| Özellik | İşleyiş |
| --- | --- |
| Doğal dilde randevu yönetimi | Oluşturma, listeleme, güncelleme, iptal ve tamamen silme |
| 24 saatlik teyit simülasyonu | Yaklaşan randevu için ekran içi bildirim ve Evet/Hayır yanıtı |
| Canlı kontrol paneli | Sohbet, randevu tablosu, yaklaşan ve teyitli randevu sayaçları |
| Kalıcı ve tutarlı kayıtlar | SQLite, oturuma bağlı kayıtlar, çakışma ve geçmiş tarih kontrolleri |
| Anahtarsız demo | Gemini olmadan temel randevu alma ve iptal işlemleri |

## Sistem mimarisi

```mermaid
flowchart LR
    UI[Streamlit paneli] -->|Doğal dil| N[n8n]
    N <-->|Araç çağrısı| G[Gemini AI]
    N -->|CRUD| API[Python API]
    UI <-->|Tablo ve teyit| API
    API <--> DB[(SQLite)]
```

## Hızlı başlangıç

Git ve Docker kurulu olmalı. Docker'ı açtıktan sonra terminalde şu komutları çalıştırın.

```bash
git clone https://github.com/Hypercan/hastane_otomasyon.git
cd hastane_otomasyon
docker compose -p mhrs-modul4 -f compose.yaml -f compose.n8n.yaml up -d --build --wait
```

1. [n8n'i açın](http://localhost:5678) ve [Gemini CRUD akışını](n8n/Hastane_ChatBot_Gemini_CRUD.json) içe aktarın.
2. Gemini model düğümüne kendi API anahtarınızı tanımlayıp akışı yayımlayın.
3. [Randevu asistanını açın](http://localhost:8501) ve sohbetten bir randevu oluşturun.

macOS'ta ilk kurulumdan sonra `Baslat.command` ve `Kapat.command` dosyaları çift tıklayarak kullanılabilir. Mevcut ayrı n8n konteyneri, Windows/Linux kurulumu ve anahtarsız mod için [ayrıntılı kurulum rehberine](docs/KURULUM.md) bakın.

## Canlı sunum

| Sohbet isteği / işlem | Beklenen sonuç |
| --- | --- |
| “Yarın Dahiliye için saat 14:00 randevu oluştur.” | Tabloda yeni aktif kayıt |
| “Randevularımı listele.” | Gemini kayıtları veritabanından okur |
| 24 saatlik teyit bildiriminin **Evet, geleceğim** düğmesi | Durum **Teyitli**, sayaç güncellenir |
| “Dahiliye randevumun saatini 13:30 yap.” | Aynı kayıt güncellenir ve tekrar teyit bekler |
| **Hayır, iptal et** | Randevu iptal durumuna geçer |
| “İptal edilen randevumu tamamen sil.” | Kayıt veritabanından kaldırılır |

Bildirim için başlangıcına 24 saat veya daha az kalan bir randevu seçin. Ekran açıkken teyitler 30 saniyede bir kontrol edilir. [Dört dakikalık sunum rehberi](docs/SUNUM_DEMOSU.md).

## Proje yapısı

```text
hastane_otomasyon/
├── app.py                    # Streamlit sohbet ve kontrol paneli
├── .streamlit/               # Arayüz teması ve CSS
├── mhrs/                     # API, CRUD, Türkçe ayrıştırma ve bildirimler
├── n8n/                      # Gemini iş akışları
├── scripts/                  # Doğrulama ve anahtar tarama araçları
├── tests/                    # Birim, API ve Streamlit testleri
├── docs/                     # Kurulum, sunum ve ekip belgeleri
└── compose.yaml              # Docker servisleri
```

## Testler

Çalışan Streamlit konteynerinde testleri çalıştırın.

```bash
docker compose -p mhrs-modul4 exec -T streamlit python -m unittest discover -s tests -v
```

GitHub Actions testleri ve anahtar taramasını her push ve pull request için çalıştırır. [Doğrulama ve test belgeleri](docs/DOGRULAMA.md).

## Proje kapsamı

Randevular sentetiktir. Teyitler ekran içi simülasyon olarak çalışır. Gerçek MHRS bağlantısı, SMS/e-posta gönderimi ve diğer ekip modülleriyle entegrasyon bu sürümün kapsamı dışındadır. Her ekip üyesi kendi yerel veritabanını ve Gemini anahtarını kullanır. [Anahtar güvenliği](docs/ANAHTAR_GUVENLIGI.md).
