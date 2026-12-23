# İlk kez birlikte çalışacak ekip için rehber

**İlk adım: Fırat, arkadaşlarını GitHub deposuna katkı veren olarak davet etsin.**

Depo: https://github.com/Hypercan/hastane_otomasyon

Ortak sunucu kurulumu iptal edildi. Herkes kendi bilgisayarında çalışacak; GitHub üzerinden kodları birleştireceğiz. İlk kurulum yaklaşık 20–40 dakika, günlük güncellemeleri alma yaklaşık 2–5 dakika sürer; indirme süresi bağlantıya bağlıdır.

## Neler ortak, neler ayrı?

| GitHub üzerinden ortak | Her bilgisayarda ayrı |
| --- | --- |
| Python kodu ve Streamlit ekranı | SQLite randevu kayıtları |
| Anahtar içermeyen n8n akış dosyaları | n8n hesabı ve credential kayıtları |
| Testler ve kullanım belgeleri | Gemini/OpenAI API anahtarları |

Arkadaşının oluşturduğu randevu senin ekranına gelmez. Yazdığı özellik ise birleştirildikten ve sen kendi kopyanı güncelledikten sonra sende çalışır. `localhost`, o adresi açan kişinin kendi bilgisayarıdır.

## 1. Bir kez yapılacak kurulum

1. Herkes kendi GitHub hesabını kullansın. Fırat, depoda **Settings → Collaborators → Add people** ile arkadaşlarını davet etsin. Arkadaşları daveti kabul etsin. Hesap/parola paylaşmayın.
2. Herkes [GitHub Desktop](https://desktop.github.com/) ve Docker Desktop kursun. GitHub Desktop, Git komutları yerine düğmelerle çalışmayı sağlar.
3. GitHub Desktop'ta **File → Clone repository → URL** bölümüne depo adresini yazıp **Clone** seçin. Her gün ZIP indirip dosyaları üst üste kopyalamayın.
4. [Windows/macOS/Linux kurulumunu](KURULUM.md#1-bilgisayarı-hazırla) tamamlayın. Sonraki açılışlarda Mac'te `Baslat.command` kullanılabilir. Windows'ta PowerShell, Linux'ta Terminal kullanın; `.command` dosyası macOS içindir.
5. Gemini kullanacak kişi kendi anahtarını kendi n8n credential'ına eklesin. Başkasının credential kimliği kendi bilgisayarında çalışmaz. Anahtarsız geliştirme seçeneği aşağıda anlatılıyor.

## 2. Her yeni görevde arkadaşın ne yapacak?

1. GitHub Desktop'ta **Current Branch → main** seçsin. Kaydedilmemiş çalışması yokken **Fetch origin**, görünürse **Pull origin** yapsın. Böylece son çalışan sürümü alsın.
2. **Current Branch → New Branch** ile `main` üzerinden bir dal açsın. Örnek: `bonus/hatirlatma-ayse`. Bir dalda tek görev yapılsın.
3. Özelliği kendi bilgisayarında geliştirip test etsin. Aynı dosyayı değiştirecek kişiler önce görev paylaşsın.
4. **Changes** ekranında gönderilecek dosyaları kontrol etsin. Açıklama yazıp **Commit to …** seçsin. Sonra **Publish branch** veya **Push origin** yapsın.
5. **Create Pull Request** ile hedefi `main` olan değişiklik isteği açsın. Ne değiştiğini ve nasıl test edildiğini yazsın. İsteğin açılması ana sürümü değiştirmez.

| Terim | Anlamı |
| --- | --- |
| main / branch | Ortak ana sürüm / bir görevi geliştirdiğiniz ayrı dal |
| Commit | Değişikliği kendi bilgisayarında Git kaydı olarak saklama |
| Push / Pull | GitHub'a gönderme / GitHub'daki güncellemeyi indirme |
| Pull Request (PR) | Değişikliğin ana sürüme eklenmesi için inceleme isteği |
| Merge | İncelenen değişikliği ana sürümde birleştirme |

## 3. Fırat nasıl birleştirecek?

1. GitHub'da **Pull requests** bölümünden isteği aç. **Files changed** ile dosyaları incele; anahtar veya veritabanı bulunmadığını kontrol et.
2. **Checks** bölümündeki test ve anahtar taraması yeşil olsun. Kırmızıysa arkadaşın aynı dalda düzeltip tekrar Push yapsın; aynı PR güncellenir.
3. GitHub Desktop'ta arkadaşının dalını açıp Docker'ı yeniden kur. Özelliği yerelde dene. Akış JSON'u değiştiyse n8n'e ayrıca içe aktar; aşağıdaki prosedürü kullan.
4. Sorun yoksa GitHub'da **Squash and merge** seç. Başlangıçta birleştirmeyi yalnızca Fırat yapsın. Bu bir ekip kuralıdır; zorunlu dal koruması ayarlandığı anlamına gelmez.
5. Herkes `main` dalına dönüp **Fetch/Pull origin** yapsın. Uygulamayı yeniden kurup çalıştırsın. Bir sonraki görev için yeni dal açılsın.

## 4. Güncelleme kendi ekranıma nasıl gelir?

Python veya ekran kodu değiştiyse Pull yaptıktan sonra proje klasöründe:

```bash
docker compose -p mhrs-modul4 -f compose.yaml -f compose.n8n.yaml up -d --build --wait
```

Tarayıcıyı yenileyin. Mac'te `Baslat.command` da yeniden kurar. Mevcut randevu volume'ü silinmez.

Bu komut yeni üç servisli kurulum içindir. Önceki ayrı `n8n` konteynerini kullanıyorsanız [kurulum rehberindeki eski kurulum komutunu](KURULUM.md#2-projeyi-başlat) veya Mac'te `Baslat.command` dosyasını kullanın.

**GitHub'da Merge yapmak, bilgisayarlardaki uygulamaları otomatik güncellemez.** Herkes Pull ve yeniden kurma adımını yapmalıdır.

## 5. n8n akışına ekleme yapılacaksa

**Git Pull yapmak n8n'in içindeki akışı otomatik güncellemez.** JSON dosyası ile n8n ekranındaki akış ayrı kopyalardır.

1. Akışı değiştirecek kişi mevcut akışı **Download** ile yedeklesin. Bir kopyasında çalışsın; önce test URL'si veya n8n test çalıştırmasıyla denesin.
2. Kendi Gemini credential'ı ve sentetik kayıtlarıyla test etsin. System prompt değiştiyse `n8n/Gemini_System_Prompt.txt` dosyasını da güncellesin.
3. JSON indirsin. Credential ad/kimlik referanslarını, sabit kimlik doğrulama başlıklarını, düğümlere yazılmış anahtarları ve sabitlenmiş test verilerini kontrol edip temizlesin. `.n8n` klasörünü veya credential yedeğini paylaşmasın.
4. Ana akış değişiyorsa `n8n/Hastane_ChatBot_Gemini_CRUD.json` güncellensin. Ayrı bonus akışıysa `n8n/Bonus_Hatirlatma.json` gibi yeni dosya eklensin. Aynı GitHub dalı ve PR üzerinden gönderilsin. Ana JSON değişince repodaki türevini de `python3 scripts/build_cloud_workflow.py` ile üretin; Windows'ta komut `python` olabilir. Bu betik sunucu başlatmaz.
5. Birleştirme sonrası herkes güncel JSON'u n8n'e **Import from File** ile alsın ve kendi credential'ını seçsin. Aynı webhook adresine sahip iki akışı birlikte yayımlamayın. Yeni kopya hazırken eskisini yayından kaldırıp yenisini yayımlayın; hata varsa eskiyi yeniden yayımlayın.

Ana n8n JSON'unu aynı anda tek kişi düzenlesin. Hatırlatma gibi ek işler ayrı akışlarda geliştirilebilir. JSON çakışmasını, düğüm bağlantılarını anlamadan otomatik çözdürmeyin.

## 6. Nasıl test edeceğiz?

Docker ve uygulama çalışırken proje klasöründe:

```bash
docker compose -p mhrs-modul4 exec -T api python -m unittest discover -s tests -v
```

Docker'da Git gerektiren bir test `skipped` olabilir; kalan testler geçmeli. GitHub Actions testleri ve Git geçmişindeki anahtar taramasını ayrıca çalıştırır.

Gemini/akış değiştiyse gerçek sohbetten **oluştur → göster → güncelle → iptal → tamamen sil** senaryosunu da deneyin. Tablodaki sonucu kontrol edin. Uygun Python kurulumunda `python3 scripts/ai_crud_check.py` bunu otomatik sınar; gerçek Gemini kotası kullanır.

Test başarısızsa ana sürüme birleştirmeyin. Hata mesajını ve beklenen davranışı PR'a yazın.

## 7. Anahtarsız geliştirmek isteyen arkadaş

Python, tablo veya test geliştirmek için n8n/Gemini zorunlu değildir:

```bash
docker compose -p mhrs-modul4 -f compose.yaml -f compose.standalone.yaml up -d --build
```

Ekranda **Temel demo (anahtarsız)** seçilsin. Bu mod eski alma/iptal kurallarını kullanır; AI diyalog/CRUD doğrulaması sayılmaz. Veri katmanının tam CRUD testleri anahtarsız çalışır.

Yeni üç servisli Gemini düzenine dönüş (eski ayrı `n8n` konteynerin varsa [kurulum rehberindeki eski kurulum bölümünü](KURULUM.md#2-projeyi-başlat) kullan):

```bash
docker compose -p mhrs-modul4 -f compose.yaml -f compose.n8n.yaml up -d --build --wait
```

## 8. İlk görev paylaşımı önerisi

| Kişi | Görev | Dal |
| --- | --- | --- |
| Fırat | Ana sürüm, birleştirme, sunum provası | Her düzeltmeye ayrı dal |
| Arkadaş 1 | 24 saat önce hatırlatma simülasyonu | `bonus/hatirlatma` |
| Arkadaş 2 | Hatırlatmaya Evet/Hayır yanıtıyla teyit | `bonus/teyit` |
| Arkadaş 3 / ortak test | Farklı Türkçe ifadeler ve hata durumları | `test/diyaloglar` |

Teyit görevi hatırlatmanın mesaj/kayıt biçimine bağlıdır. İki kişi önce bu biçimi belirlesin. Yeni özellik mevcut API doğrulamasını ve oturum yalıtımını korusun.

## 9. Sorun olursa

1. Kaydedilmemiş değişiklik varken Pull yapmayın veya dal değiştirmeyin. Önce kendi dalınıza Commit edin.
2. “Conflict”, aynı satırların iki farklı şekilde değiştiği anlamına gelir. İlgili kişiler birlikte karşılaştırsın; çözümden sonra testleri yeniden çalıştırsın.
3. Hatalı değişiklik birleştiyse PR'dan **Revert** ile geri alma isteği açın, inceleyip birleştirin. Herkes Pull edip yeniden kursun. n8n değiştiyse eski JSON'u da geri yükleyin.
4. Anahtar yanlışlıkla GitHub'a giderse yalnızca dosyadan silmek yetmez. Sağlayıcısında iptal edip yenisini üretin; Git geçmişi temizliğini birlikte yapın. Zorla gönderim yapmayın.
5. Sunumdan bir gün önce çalışan sürümü sabitleyin. Sunum bilgisayarında tam CRUD provasını yapıp commit numarasını not edin. Son dakika özellik birleştirmeyin.

## Arkadaşlara gönderilecek kısa mesaj

> Projeyi GitHub Desktop ile klonlayacağız; herkes kendi bilgisayarında çalışacak. Yeni işe başlamadan main dalını Pull edin. Kendi görev dalınızı açıp değişikliği test edin, Commit/Push yapın ve main için Pull Request açın. Birleştirmeyi Fırat yapacak. Sonrasında herkes Pull edip Docker'ı yeniden kuracak. n8n JSON değiştiyse ayrıca içe aktarılacak. API anahtarı, credential yedeği ve randevu veritabanı paylaşmıyoruz.

Kaynaklar: [GitHub Flow](https://docs.github.com/en/get-started/using-github/github-flow), [GitHub Desktop ile klonlama](https://docs.github.com/en/desktop/adding-and-cloning-repositories/cloning-and-forking-repositories-from-github-desktop), [dal oluşturma](https://docs.github.com/en/desktop/making-changes-in-a-branch/managing-branches-in-github-desktop), [n8n JSON içe/dışa aktarma ve credential uyarısı](https://docs.n8n.io/workflows/export-import/).
