# Güncel Gemini anahtar güvenliği

Kullanıcının tercihiyle yeni AI akışı Google Gemini kullanır; OpenAI kullanılmaz. Anahtar kullanıcı tarafından doğrudan n8n **Google Gemini(PaLM) API** credential alanına girildi. Sohbet, Python kaynak kodu, Streamlit ve GitHub'a eklenmedi. n8n credential'ları şifreli saklanır.

Gemini akışının JSON dışa aktarımından credential referansları da çıkarılır. Oturum kimliği modelin seçtiği alan değildir; CRUD aracına n8n bağlar. Uygulama sadece sentetik demo verisi içindir. Gemini modundaki konuşma ve araç sonuçları model yanıtı için Google API'ye gönderilir; gerçek hasta verisi girmeyin.

Git dosyaları ve geçmişi hem OpenAI hem Google API anahtar desenleri için taranır. Bu tarama başka uygulamalar, geçmiş mesajlar veya hesap kullanımına ilişkin tam güvenlik garantisi değildir. Anahtarınızı veya `.n8n` klasörünüzü arkadaşlarınızla paylaşmayın.

---

Aşağıdaki bölüm önceki, AI kullanmayan çekirdek sürümün tarihsel kontrol kaydıdır; güncel AI modu yukarıda açıklanmıştır.

# OpenAI API anahtarı kontrolü

Kontrol tarihi: 9 Aralık 2026. Anahtar değerleri okunabilir biçimde dışa aktarılmadı ve hiçbir rapora yazılmadı.

## Gözlenen sonuçlar

| Kontrol | Sonuç |
| --- | --- |
| Projenin Git geçmişi | İlk incelemede 20 blob tarandı; OpenAI anahtar deseni bulunmadı. Güncel dosyalar ve geçmiş aktarım öncesi tekrar taranır. |
| Aktif Hastane ChatBot akışı | Beş düğüm var; OpenAI düğümü ve credential referansı yok. |
| Aktif n8n akışı ve uygulama kodu | OpenAI adresine çağrı yapan kod yok. Bu akış OpenAI kullanım ücreti üretmez. |
| Yerel n8n credential kaydı | Bir OpenAI credential kaydı var; veritabanındaki değer şifreli biçimde saklanıyor. Şifresi çözülmedi. |
| Yerel n8n yapılandırması | Dosya izni `600`: yalnızca dosya sahibinin okuma/yazma izni var. |
| n8n konteyner ortamı | OpenAI adlı ortam değişkeni bulunmadı. |
| GitHub'a gönderilen workflow JSON'ları | Credential değerleri ve referansları çıkarıldı; anahtar içermez. |

n8n, credential'ları veritabanına yazmadan önce yerel şifreleme anahtarıyla şifreler. Şifreleme anahtarı varsayılan olarak `.n8n` altında oluşturulur. Bu nedenle `.n8n` klasörü bir ekip paylaşım dosyası değildir. [n8n belgesi](https://docs.n8n.io/deploy/host-n8n/configure-n8n/basic-configuration/configuration-examples/set-a-custom-encryption-key.md)

## Kontrolün sınırları

Bu sonuçlar incelenen proje, yerel n8n metadata'sı ve Git nesneleriyle sınırlıdır. Anahtarın daha önce başka bir uygulamada, mesajda, ekran görüntüsünde veya depoda paylaşılmadığını kanıtlamaz. OpenAI hesabının geçmiş kullanım/billing ekranına girilmedi. Bilgisayarın tamamına veya n8n yöneticiliğine erişimi olan birine karşı yalnızca veritabanı şifrelemesi yeterli değildir.

Mevcut n8n konteyneri `0.0.0.0:5678` üzerinden yayımlanıyor; ağ ve güvenlik duvarına bağlı olarak yerel ağdan erişilebilir. Proje API'si ve Streamlit portları yalnızca `127.0.0.1` üzerinde. n8n'i internete açmayın; demo için yönetici hesabı veya bilgisayar erişimi paylaşmayın. Mevcut n8n bağlantılarını bozmamak için konteynerin ağ ayarı değiştirilmedi.

## Ekip için uygulama kuralı

- Çekirdeği çalıştırmak için OpenAI anahtarı gerekmez; arkadaşlarınıza anahtarınızı vermeyin.
- `.env`, credential dışa aktarımları, `.n8n`, veritabanı veya kişisel Docker yedekleri Git'e eklenmez.
- İleride LLM özelliği eklenirse herkes kendi erişimini kullanır; tarayıcıya anahtar konmaz. [OpenAI anahtar güvenliği](https://help.openai.com/en/articles/5112595-best-practices-for-api-key-safety)
- Şüpheli kullanım varsa [Usage](https://platform.openai.com/usage) ekranından kontrol edin. Sızıntı şüphesi oluşursa [API Keys](https://platform.openai.com/api-keys) üzerinden anahtarı değiştirin. Bu incelemede sızıntı bulgusu yok; otomatik anahtar değişimi yapılmadı.

## Otomatik kontrol

```bash
python3 scripts/check_secrets.py --history
```

Yalnızca dosya yolları ve sonuç yazılır; eşleşen anahtar değeri basılmaz. GitHub Actions da bu kontrolü çalıştırır. Desen taraması tam bir güvenlik garantisi değildir; önleyici bir kontroldür.
