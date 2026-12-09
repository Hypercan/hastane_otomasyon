# Ortak sunucu: Railway

**Durum: kurulum dosyaları hazır; henüz buluta kurulmadı. Ortak internet adresi henüz yok.**

## Kullanırken ne yapacağız?

1. Tek bir internet bağlantısını açacağız.
2. Ekip parolasını gireceğiz.
3. Asistandan randevu oluşturmasını, göstermesini, güncellemesini, iptal etmesini veya silmesini isteyeceğiz.
4. Herkes aynı tabloyu görecek. Başka birinin değişikliğini görmek için **Tabloyu yenile** düğmesine basacağız.
5. Sunum bitince sekmeyi kapatacağız. Bulut sunucusu çalışmaya devam edecek; Mac'in ve Docker'ın açık olması gerekmeyecek.

Sohbet geçmişleri tarayıcı oturumuna özeldir. Ortak olan randevu tablosudur. Aynı kaydı iki kişi değiştirirse son tamamlanan geçerli işlem uygulanır. Demo için sırayla işlem yapın.

## Neden GitHub Pages değil?

GitHub Pages HTML/CSS/JavaScript yayımlar. Bu projedeki Python, SQLite ve n8n için çalışan bir arka uç gerekir. GitHub kodları saklar; Railway uygulamayı çalıştırır. Vercel yerine mevcut Docker yapısını koruyan Railway seçildi.

## Kurulacak yapı

| Parça | Görevi | İnternetten erişim |
| --- | --- | --- |
| web | Streamlit sohbeti ve ortak tablo | HTTPS + ekip parolası |
| api | CRUD işlemleri ve SQLite | Yalnızca Railway özel ağı |
| n8n | Gemini asistanı ve araç çağrıları | Yönetim: n8n hesabı; webhook: gizli Header Auth |

İki kalıcı disk vardır: randevu veritabanı ve n8n ayarları/şifreli credential'ları. Her servis tek kopya çalışır. SQLite için aynı diski birden fazla sunucuya dağıtmayın.

Yerel bilgisayardaki kayıtlar ve credential'lar otomatik taşınmaz. Bulut ayrı, temiz bir demo olacaktır. Yerel n8n klasörünü yüklemeyin; başka akış ve anahtarlar içerebilir.

## Hesap bağlantısından sonra uygulayacağımız kurulum

1. Kullanıcının Railway hesabında yalnızca bu proje için yeni bir proje oluştur. Plan ve maliyeti göster; ücret gerekiyorsa kullanıcı onayı al.
2. Railway ortamında dört ayrı gizli değer üret: `MHRS_DEMO_PASSWORD`, `MHRS_SHARED_WORKSPACE` (32 hex), `MHRS_N8N_WEBHOOK_TOKEN` ve `N8N_ENCRYPTION_KEY` (en az 32 rastgele karakter). Son üç değeri ekip üyeleriyle paylaşma. Değerleri Git'e, loglara veya sohbete yazma. `N8N_ENCRYPTION_KEY` değişirse mevcut credential'lar açılamaz; diski ve anahtarı birlikte koru.
3. `.railway` klasöründe `npm ci` çalıştır. Railway CLI ile yeni projeye bağlan; `railway config plan` çıktısını incele. Üç servis ve iki disk oluşturmalı; silme işlemi içermemeli. Ardından `railway config apply` uygula. `api` için internet alan adı oluşturma. `web` (8501) ve `n8n` (5678) için Railway HTTPS alan adı oluştur.
4. Bulut n8n'de sahip hesabını oluştur. `n8n/Hastane_ChatBot_Bulut.json` dosyasını içe aktar. **Gemini Chat Model** düğümüne Gemini credential ekle. **Gemini Chat API** düğümüne Header Auth credential ekle: Name=`X-MHRS-Token`, Value=Railway'deki `MHRS_N8N_WEBHOOK_TOKEN`. İkisi de seçilmeden akışı yayımlama.
5. Akışı yayımla. Parolasız/yanlış parolalı erişimi, webhook'a tokensız erişimin reddini, iki farklı tarayıcıda ortak CRUD işlemlerini ve sunucuyu yeniden başlatınca verinin kalmasını test et. Test kayıtlarını temizle. Ancak bundan sonra ortak adresi ekiple paylaş.

`.railway/railway.ts` güncel Railway Infrastructure as Code tanımıdır. `railway.json`/`railway.toml` kullanılmaz. Yapılandırma yeni projeye uygulanmalıdır; mevcut başka bir Railway projesine uygulamak o projenin kaynaklarını etkileyebilir. Alan adları plan dosyasından sonra oluşturulur; n8n kendi `RAILWAY_PUBLIC_DOMAIN` değişkenini kullanır.

## Maliyet ve kapatma

Railway Hobby aylık 5 USD taban ücretle başlar; buna dahil kullanım aşılırsa ek ücret çıkar. Bu tutar toplam fatura üst sınırı değildir. Gemini API kullanımı ayrıca Google hesabına bağlıdır. Ücretsiz planın servis başına 0,5 GB RAM ve tek disk sınırı bu üç servis/iki disk düzeni için uygun değildir. Yerelde n8n tek başına yaklaşık 547 MiB kullandı; buluttaki tüketim ayrıca ölçülmelidir.

Sekmeyi veya Mac'i kapatmak bulut faturasını durdurmaz. Demo kullanılmayacaksa Railway'de servisleri durdurma ve kullanım sınırı seçeneklerini kontrol edeceğiz. Kalıcı diskler saklandığı sürece disk bedeli devam edebilir. Veriyi korumak istiyorsanız diskleri/projeyi silmeyin.

## Arkadaşlarım nasıl katkı verecek?

Kullanmak için: ortak bağlantı + ekip parolası yeterli. Anahtarı görmeleri gerekmez.

Kod geliştirmek için: GitHub'dan kendi dalını açıp değişiklikleri PR olarak gönderecekler. Birleştirmeden önce testler geçmeli. Railway GitHub dağıtım bağlantısı kurulduğunda ana dala birleştirilen değişiklikler ortak uygulamayı günceller. Sunum günü ana dala değişiklik birleştirmeyin.

n8n değişikliği için: önce yerel kopyada deneyip anahtarsız JSON dışa aktarımını PR'a eklesinler. Bulut n8n sahip hesabını ve Gemini anahtarını paylaşmayın; bulut akışını tek sorumlu güncellesin.

## Kaynaklar

- [GitHub Pages kapsamı](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages)
- [Railway planları](https://docs.railway.com/pricing/plans)
- [Railway Infrastructure as Code](https://docs.railway.com/infrastructure-as-code)
- [Railway kalıcı diskler](https://docs.railway.com/volumes)
- [n8n webhook kimlik doğrulaması](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.webhook)
