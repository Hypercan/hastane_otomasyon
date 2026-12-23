# Gemini CRUD sonrası bonus notu

Temel eksik bilgi sorma ve kayıt seçme diyalogları Gemini akışına eklendi. Bonus 3 bu davranışları daha fazla örnek, test ve hata kurtarma ile geliştirme işi olarak ele alınmalı. Bonus 1 ve 2, Streamlit ekranında ve SQLite katmanında uygulanmıştır.

# Bonus görevlerin durumu

Üç çekirdek görev bu bonuslar olmadan çalışır. Bonusları ayrı dallarda geliştirin; çekirdek testler geçmeye devam etmelidir. Sorumlu isimleri ekip tarafından doldurulacaktır.

## Bonus 1 — 24 saat önce teyit mesajı simülasyonu (tamamlandı)

Kod: `mhrs/reminders.py` ve `app.py`.

Streamlit açıkken 30 saniyede bir `/v1/commands` uç noktasında `{"action":"list","include_reminders":true}` komutunu oturum kimliğiyle çağırır. Başlangıcına 0–24 saat kalan gelecekteki `scheduled` kayıtları için `reminders` tablosunda tek bir bildirim üretilir. Yanıtlanan, iptal edilmiş veya geçmiş randevular bekleyen teyitler arasında gösterilmez.

24 saat sınırı, saat dilimi, iptal edilmiş kayıtların atlanması ve bildirim kimliğinin kalıcı olması test edilmiştir.

## Bonus 2 — Evet/Hayır ile teyit (tamamlandı)

Kod: `mhrs/reminders.py` ve `mhrs/commands.py`.

Ekrandaki düğmeler `{"action":"respond_reminder","reminder_id":"…","accepted":true}` komutunu gönderir. Evet için `confirmed`, Hayır (`accepted:false`) için `cancelled` durumuna geçilir. Randevu bilgisi değişirse önceki bildirim geçersiz olur ve yeni teyit beklenir.

Geçersiz/başka oturuma ait bildirim, tekrar yanıt, randevu değişikliği ve ekran düğmelerinin SQLite sonucuna etkisi test edilmiştir.

## Bonus 3 — Eksik/anlaşılmayan mesajlarda çok turlu diyalog

Önerilen dal: `bonus/eksik-bilgi-diyalogu`.

Yeni modül: `mhrs/bonuses/dialogue.py`. Çekirdeğin `missing_fields` ve `unsupported_intent` sonuçlarını kullanın; niyet/bölüm/tarih/saat taslağını oturuma bağlı ayrı tabloda tutun. Eksik alanı tek tek sorun. Tamamlanan taslağı doğrulama ve kayıt için mevcut servise gönderin; doğrulayıcıyı atlamayın.

Kabul: farklı oturumlar karışmaz; kullanıcı düzeltmesi eski değeri değiştirir; vazgeçme taslağı temizler; belirsiz saat sessizce seçilmez; tamamlanmadan randevu oluşturulmaz. Bonus katmanı kapalıyken üç çekirdek görev aynı şekilde çalışır.

## Birleştirme sırası

1. Her bonus kendi modülünü ve testlerini ekler.
2. `python -m unittest discover -s tests -v` çalıştırılır.
3. Bir pull request açılır; çekirdekten bağımsızlığı kontrol edilir.
4. Yeni API ucu veya n8n düğümü gerekiyorsa sözleşmesi README'ye eklenir.
