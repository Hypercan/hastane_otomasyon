# Arkadaşlar projeye nasıl katkı verecek?

## 1. Herkes kendi bilgisayarında çalışır

Fırat'ın OpenAI anahtarı, `.n8n` klasörü, credential veritabanı veya Docker volume'ü paylaşılmaz. Çekirdek sürüm için hiç kimsenin OpenAI anahtarına ihtiyacı yoktur.

```bash
git clone https://github.com/Hypercan/hastane_otomasyon.git
cd hastane_otomasyon
docker compose -p mhrs-modul4 -f compose.yaml -f compose.standalone.yaml up -d --build
```

`http://localhost:8501` üzerinden çalışır. Bu geliştirme modunda Streamlit doğrudan yerel demo API'ye bağlıdır; n8n kurmak gerekmez. Her bilgisayarın veritabanı ayrıdır.

## 2. Bonus için ayrı dal açılır

```bash
git switch -c bonus/24-saat-hatirlatma
```

Diğer dallar: `bonus/teyit-yaniti`, `bonus/eksik-bilgi-diyalogu`. Görevlerin dosya konumları ve kabul ölçütleri [bonus görevlerinde](BONUS_GOREVLER.md) yazıyor. Bir kişinin başka bonus bitmeden kendi bonusunu test edebilmesi gerekir.

## 3. Kod değiştirilir ve yeniden kurulur

Python dosyaları yerel editörde değiştirilir. Kaynak kod konteynere kopyalandığı için değişiklikten sonra:

```bash
docker compose -p mhrs-modul4 -f compose.yaml -f compose.standalone.yaml up -d --build
docker compose -p mhrs-modul4 exec -T api python -m unittest discover -s tests -v
```

Git tarayıcı testi, Git kurulu olmayan çalışma imajında atlanır. Bilgisayarda Python ve Git varsa `python3 -m unittest discover -s tests -p test_secret_check.py -v` ile ayrıca çalıştırılır. GitHub Actions bütün paket ve geçmiş taramasını çalıştırır.

Yerel geliştirme modu için gerçek API kabul testi:

```bash
python3 scripts/demo_check.py --url http://localhost:8000/v1/chat
```

## 4. Değişiklik GitHub'a gönderilir

```bash
git status
git add mhrs tests docs
git diff --cached
git commit -m "Add 24-hour reminder simulation"
git push -u origin bonus/24-saat-hatirlatma
```

GitHub'da bu daldan `main` dalına pull request açılır. Testler geçmeden birleştirilmez. Doğrudan `main` üzerinde ortak değişiklik yapılmaz. Depoya yazma izni olmayan arkadaşınız GitHub'da Fork oluşturup kendi fork'undan pull request açabilir; hesap veya anahtar paylaşılmaz.

## 5. n8n değişecekse

Önce kendi yerel n8n ortamınıza `n8n/Hastane_ChatBot_Modul4.json` dosyasını aktarın. Ortak çalışan akışı doğrudan değiştirmeyin. Değişen workflow'u credential içermeyen JSON olarak dışa aktarın, `n8n/` altında sürümleyin ve pull request'e ekleyin. Python sözleşmesini değiştiren bir düğüm varsa API örneği ve testini de güncelleyin.

## 6. Sonuç birleştirilir

İnceleyen kişi: üç çekirdek görev bozulmuş mu, bonus kapalıyken sistem çalışıyor mu, başka oturumun kaydı değişiyor mu, anahtar veya gerçek hasta verisi eklenmiş mi kontrol eder. Sorumluların isimlerini ekip kendi arasında görev formuna işler.
