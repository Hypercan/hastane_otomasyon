# Arkadaşlar nasıl katkı verecek?

1. Depoyu kendi bilgisayarına klonla: `git clone https://github.com/Hypercan/hastane_otomasyon.git`.
2. [Başlat/kapat rehberindeki](BASLAT_KAPAT.md) yeni bilgisayar kurulumunu yap. Herkesin yerel SQLite verisi ayrıdır.
3. Gemini AI için herkes kendi Google AI Studio anahtarını kendi n8n credential'ına ekler. Fırat'ın Gemini/OpenAI anahtarı, `.n8n` klasörü veya credential yedeği paylaşılmaz.
4. Ayrı dal aç: `git switch -c bonus/hatirlatma`.
5. Bonusunu `mhrs/bonuses/` altında ayrı modülde ve testleriyle geliştir. Temel CRUD katmanını atlayarak SQL veya başka oturum üzerinde işlem yapma.
6. Yeniden kur: `docker compose -p mhrs-modul4 up -d --build`.
7. Test et: `docker compose -p mhrs-modul4 exec -T api python -m unittest discover -s tests -v`. Gemini bağlantısını kendi sentetik kayıtlarıyla test etmek için `python3 scripts/ai_crud_check.py` kullan.
8. Değişikliklerini kendi dalına gönder ve GitHub'da pull request aç. CI testleri ve anahtar taraması geçmeden birleştirme. Yazma izni yoksa fork üzerinden pull request açılabilir; hesap paylaşılmaz.

n8n değişikliği yapılacaksa yerel **Hastane ChatBot - Gemini CRUD** kopyası üzerinde çalış. Credential içermeyen JSON dışa aktarımını `n8n/` altında sürümle. `n8n/Gemini_System_Prompt.txt` ile düğümdeki system prompt aynı tutulmalı.

Anahtarsız geliştirmede kenar çubuğundan **Temel demo (anahtarsız)** seçilebilir; bu eski alma/iptal modudur, AI CRUD testi sayılmaz. Veri katmanının tam CRUD'u `tests/test_crud.py` ve HTTP testleriyle model çağrısı olmadan test edilir.
