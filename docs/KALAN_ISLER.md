# Güncel kapsam ve kalanlar

## Çalışan sürüm

- Streamlit sohbet ekranı ve veritabanından okunan gerçek randevu tablosu.
- Gemini ile doğal dilden oluşturma, listeleme, güncelleme, iptal ve tamamen silme.
- Eksik alanlar için soru sorma ve birden fazla kayıt varsa seçim isteme.
- Geçersiz saat, geçmiş tarih, çakışma ve başka demo oturumuna müdahaleyi servis katmanında engelleme.
- Kalıcı SQLite; aynı sayfa adresiyle demo kayıtlarına geri dönme.
- Başlat/kapat dosyaları ve kısa canlı demo rehberi.

Kullanıcının son isteğiyle ilk üç çekirdek görevin kapsamına gerçek AI ve CRUD eklendi. Önceki “tek mesajlı, yalnızca kurallı” sınır artık sadece anahtarsız eski mod için geçerlidir. Genel amaçlı hatasız Türkçe anlama garantisi verilmez; test edilen senaryolar raporda belirtilir.

## Arkadaşlara kalanlar

1. Randevudan 24 saat önce hatırlatma simülasyonu.
2. Hatırlatma bağlamında Evet/Hayır ile teyit durumu güncelleme.
3. Diyalogların daha fazla örnek, alternatif ifade, hata kurtarma ve testle geliştirilmesi. Temel eksik alan soruları artık Gemini ile çalışır; aynı işi tekrar yazmak gerekmez.

## Diğer ekiplerle entegrasyon

Modül 1'in sentetik verisi, Modül 2'nin triyajı, Modül 3'ün doktor takvimi/no-show çıktısı, Modül 5'in yedek liste/iptal olayı ve Modül 6'nın ana arayüzüne entegrasyon bekliyor. Gerçek MHRS, gerçek hasta kimlik doğrulaması ve gerçek bildirim servisi bağlı değildir.
