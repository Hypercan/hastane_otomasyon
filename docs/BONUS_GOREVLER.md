# Gemini CRUD sonrası bonus notu

Temel eksik bilgi sorma ve kayıt seçme diyalogları kullanıcının son isteğiyle Gemini akışına eklendi. Bonus 3 artık bu davranışları daha fazla örnek, test ve hata kurtarma ile geliştirme işi olarak ele alınmalı. 24 saat hatırlatma ve hatırlatma bağlamında Evet/Hayır teyidi henüz uygulanmadı. Aşağıdaki modül önerileri bu güncel kapsamla okunmalıdır.

# Arkadaşlara devredilecek bonuslar

Üç çekirdek görev bu bonuslar olmadan çalışır. Bonusları ayrı dallarda geliştirin; çekirdek testler geçmeye devam etmelidir. Sorumlu isimleri ekip tarafından doldurulacaktır.

## Bonus 1 — 24 saat önce teyit mesajı simülasyonu

Önerilen dal: `bonus/24-saat-hatirlatma`.

Yeni modül: `mhrs/bonuses/reminders.py`. `scheduled` durumundaki, başlangıcına 24 saat kalan kayıtları bulup **simülasyon** mesajı üretin. Gerçek SMS/e-posta göndermeyin. Test edilebilir `now` parametresi ve hatırlatmalar için ayrı bir tablo kullanın; aynı kayıt için tekrar mesaj üretmeyin. n8n zamanlayıcısı bu modülün yeni API ucunu çağırabilir.

Kabul: 24 saat aralığı, saat dilimi, iptal edilmiş kayıtların atlanması ve aynı hatırlatmanın ikinci kez üretilmemesi test edilir. Randevu oluşturma bu modülü çağırmak zorunda değildir.

## Bonus 2 — Evet/Hayır ile teyit

Önerilen dal: `bonus/teyit-yaniti`.

Yeni modül: `mhrs/bonuses/confirmation.py`. Bonus 1'in bekleyen teyit bağlamını `appointment_id` ve `session_id` ile eşleyin. `Evet` için `confirmed`, `Hayır` için `cancelled` durumuna geçin. Çekirdek şemada `confirmed` değeri için yer hazırdır; çekirdek şu anda Evet/Hayır'ı işlemez.

Kabul: bağlam yokken Evet/Hayır hiçbir kayıt değiştirmez; başka oturumun teyidi reddedilir; iptal edilmiş veya geçmiş kayıt yeniden etkinleşmez; tekrar yanıt idempotent olur. Bonus 1 olmadan da sentetik bekleyen bağlamla test edilebilmelidir.

## Bonus 3 — Eksik/anlaşılmayan mesajlarda çok turlu diyalog

Önerilen dal: `bonus/eksik-bilgi-diyalogu`.

Yeni modül: `mhrs/bonuses/dialogue.py`. Çekirdeğin `missing_fields` ve `unsupported_intent` sonuçlarını kullanın; niyet/bölüm/tarih/saat taslağını oturuma bağlı ayrı tabloda tutun. Eksik alanı tek tek sorun. Tamamlanan taslağı doğrulama ve kayıt için mevcut servise gönderin; doğrulayıcıyı atlamayın.

Kabul: farklı oturumlar karışmaz; kullanıcı düzeltmesi eski değeri değiştirir; vazgeçme taslağı temizler; belirsiz saat sessizce seçilmez; tamamlanmadan randevu oluşturulmaz. Bonus katmanı kapalıyken üç çekirdek görev aynı şekilde çalışır.

## Birleştirme sırası

1. Her bonus kendi modülünü ve testlerini ekler.
2. `python -m unittest discover -s tests -v` çalıştırılır.
3. Bir pull request açılır; çekirdekten bağımsızlığı kontrol edilir.
4. Yeni API ucu veya n8n düğümü gerekiyorsa sözleşmesi README'ye eklenir.
