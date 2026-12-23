# Ayrıntılı kurulum ve kullanım rehberi

[Proje ana sayfasına dön](../README.md)

**İlk kez geliyorsan: işletim sisteminin kurulum bölümünü aç, ardından “Projeyi başlat” adımına geç.**

Gemini ile konuşarak demo randevu **oluştur, listele, güncelle, iptal et ve tamamen sil**. Sonucu sohbetin yanındaki gerçek SQLite tablosunda gör. Randevuya 24 saat kala ekran içi teyit bildirimi al ve Evet/Hayır düğmeleriyle durumunu güncelle.

**Mevcut düzen:** herkes kendi bilgisayarında çalışır. Kodlar GitHub'da ortak; randevular ve API anahtarları her bilgisayarda ayrıdır. Ortak sunucu kurulumu iptal edildi. Gerçek MHRS bağlantısı yoktur; sentetik veri kullanın.

| Yapacağın iş | Git |
| --- | --- |
| İlk kurulum · yaklaşık 20–40 dakika | [1. Bilgisayarı hazırla](#1-bilgisayarı-hazırla) |
| Projeyi çalıştır ve Gemini'yi bağla · yaklaşık 10 dakika | [2. Projeyi başlat](#2-projeyi-başlat) |
| Günlük aç/kapat ve sunum denemesi · yaklaşık 2–5 dakika | [3. Kullan ve kapat](#3-kullan-ve-kapat) |
| Özellik ekle veya güncelle | [4. Birlikte geliştirin](#4-birlikte-geliştirin) |
| Bir şey çalışmıyor | [5. Sorunu bul](#5-sorunu-bul) |

Süreler internet hızına ve bilgisayara bağlıdır. Docker ilk seferde imajları indirir; sonraki açılışlar daha kısadır.

## 1. Bilgisayarı hazırla

**Yalnızca kendi işletim sisteminin bölümünü aç.** Ana kurulumda bilgisayarına ayrıca Python, Node.js veya SQLite kurman gerekmez; bunlar Docker içinde çalışır.

<details>
<summary><strong>Windows · PowerShell kullan</strong></summary>

1. [Git for Windows](https://git-scm.com/downloads/win) kur. Kurulumdan sonra yeni bir PowerShell penceresi aç.
2. [Docker Desktop for Windows](https://docs.docker.com/desktop/setup/install/windows-install/) kur. WSL 2 tabanlı kurulumu kullan; kurucu WSL/yeniden başlatma isterse resmi yönergeleri tamamla.
3. Docker Desktop'ı aç. **Linux containers** modunda çalışsın; uygulama hazır olana kadar bekle.
4. PowerShell'de aşağıdaki kontrolleri çalıştır. Üçü de hata vermiyorsa **2. bölüme geç**.

```powershell
git --version
docker info
docker compose version
```

Komutları Windows PowerShell'de veya seçtiğin WSL terminalinde tutarlı biçimde çalıştır. Windows için bu rehber PowerShell kullanır. `.command` dosyaları Windows'ta çalışmaz.

</details>

<details>
<summary><strong>macOS · Terminal kullan</strong></summary>

1. [Git](https://git-scm.com/downloads/mac) kur veya mevcut kurulumunu kontrol et. `git --version` Apple komut satırı araçlarını kurmanı isterse kurulumunu tamamla.
2. [Docker Desktop for Mac](https://docs.docker.com/desktop/setup/install/mac-install/) kur. Apple Silicon / Intel seçeneğini işlemcine göre seç.
3. Docker Desktop'ı aç ve hazır olmasını bekle.
4. Terminal'de aşağıdaki kontrolleri çalıştır. Üçü de hata vermiyorsa **2. bölüme geç**.

```bash
git --version
docker info
docker compose version
```

İlk kurulum tamamlandıktan sonra `Baslat.command` ve `Kapat.command` dosyalarını kullanabilirsin. macOS çalıştırmayı engellerse aşağıdaki terminal komutlarıyla devam et.

</details>

<details>
<summary><strong>Linux · Terminal kullan</strong></summary>

1. Dağıtımının paket yöneticisiyle Git kur. Ubuntu/Debian örneği: `sudo apt update` ardından `sudo apt install git`.
2. [Docker Engine'i dağıtımına uygun resmi adımlarla](https://docs.docker.com/engine/install/) kur. [Docker Compose eklentisini](https://docs.docker.com/compose/install/linux/) de kur. Alternatif olarak desteklenen dağıtımlarda [Docker Desktop for Linux](https://docs.docker.com/desktop/setup/install/linux/) kullanabilirsin; ikisini birlikte kurman gerekmez.
3. Docker servisini başlat. systemd kullanan Docker Engine kurulumunda: `sudo systemctl start docker`. Docker Desktop seçtiysen uygulamayı aç.
4. Aşağıdaki kontrolleri çalıştır. Üçü de hata vermiyorsa **2. bölüme geç**.

```bash
git --version
docker info
docker compose version
```

Docker soketi için `permission denied` alırsan [resmi kullanıcı erişimi adımlarını](https://docs.docker.com/engine/install/linux-postinstall/) uygula. Docker grubunun yönetici düzeyinde yetki verdiğini dikkate al. Buradaki komutlar, Docker'a erişebilen bir kullanıcıyla çalıştığını varsayar.

Yeni kurulumda servisler aynı Docker ağında haberleşir; Linux için IP adresi veya workflow URL'si değiştirmen gerekmez. `.command` dosyaları macOS içindir; Linux'ta aşağıdaki Docker komutlarını kullan.

</details>

## 2. Projeyi başlat

### A. Dosyaları indir — yalnızca ilk kurulumda

PowerShell veya Terminal'de projeyi saklamak istediğin klasöre geç. Aşağıdaki iki satırı sırayla çalıştır:

```bash
git clone https://github.com/Hypercan/hastane_otomasyon.git
cd hastane_otomasyon
```

**Başarı işareti:** bulunduğun klasörde `README.md`, `compose.yaml` ve `compose.n8n.yaml` var.

Daha önce klonladıysan tekrar klonlama; mevcut proje klasörüne geç. GitHub Desktop kullanıyorsan **File → Clone repository → URL** ile aynı depoyu indirebilirsin; komutlar için o klasörde terminal aç.

<details>
<summary><strong>Bilgisayarında bu projenin eski, ayrı “n8n” konteyneri zaten varsa</strong></summary>

Mevcut credential ve verilerini korumak için ilk kurulum komutunu tekrar uygulama. Bu projede daha önce kurduğumuz macOS/Windows düzeninde şunu kullan:

```bash
docker start n8n
docker compose -p mhrs-modul4 up -d --build
```

Mac'te güncel `Baslat.command` eski kurulumu tanır. Yeni n8n volume'üne otomatik taşıma yapılmaz. Yeni kurulumun n8n'i farklı konteyner/volume kullanır; iki kurulum 5678 portunu aynı anda kullanamaz. Eski native Linux kurulumunu taşımak için önce veri ve ağ düzenini inceleyin; eski konteyneri/volume'ü silerek başlamayın.

</details>

### B. Üç servisi birlikte başlat — yeni kurulum, tüm işletim sistemleri

Docker çalışırken proje klasöründe:

```bash
docker compose -p mhrs-modul4 -f compose.yaml -f compose.n8n.yaml up -d --build --wait
```

Bu komut **n8n + Python API + Streamlit ekranını** başlatır. Komut servislerin hazır olmasını bekler; ilk açılışta n8n veritabanı hazırlanır.

| Adres | Ne için? |
| --- | --- |
| [localhost:5678](http://localhost:5678) | n8n kurulumu, akış ve credential |
| [localhost:8501](http://localhost:8501) | Kullanacağın sohbet ve randevu tablosu |
| [localhost:8000/health](http://localhost:8000/health) | API kontrolü; `status: ok` beklenir |

`localhost` senin bilgisayarındır. Bu adresi arkadaşına gönderdiğinde senin uygulamana bağlanmaz.

### C. Gemini'yi bağla — yalnızca ilk kurulumda

1. [n8n'i aç](http://localhost:5678). İlk açılışta kendi yerel sahip hesabını oluştur.
2. Yeni workflow aç. Menüden **Import from File** seçip [n8n/Hastane_ChatBot_Gemini_CRUD.json](../n8n/Hastane_ChatBot_Gemini_CRUD.json) dosyasını içe aktar. Yerel kurulum için `Bulut` dosyasını seçme.
3. **Gemini Chat Model → Credential → Create new → Google Gemini(PaLM) API** yolunu aç. Kendi [Google AI Studio API anahtarını](https://aistudio.google.com/apikey) girip kaydet. Anahtarı sohbet mesajına veya kaynak koda yazma.
4. Credential'ın model düğümünde seçili olduğunu doğrula. Akışı kaydet ve **Publish** yap. Sürümüne göre bu işlem **Active** olarak adlandırılabilir. Kullanılan model `models/gemini-3.5-flash-lite`; hesabında erişim/kota yoksa araç çağrısını destekleyen erişilebilir bir Gemini modeli seç.
5. [Sohbeti aç](http://localhost:8501), **Gemini AI** seç ve `Randevularımı göster.` yaz. Yanıt geliyor ve tablo bağlantı hatası vermiyorsa **kurulum tamam**.

System prompt, hafıza ve CRUD aracı akışta hazırdır. [System prompt metni](../n8n/Gemini_System_Prompt.txt). Herkes kendi anahtarını kullanır; başka bir bilgisayarın credential'ı GitHub'dan gelmez. Gemini internet ve kullanılabilir API kotası gerektirir; sağlayıcı ücretleri hesabına bağlıdır. OpenAI anahtarı gerekmez.

<details>
<summary><strong>Gemini anahtarım yok; yalnızca ekranı ve veri katmanını geliştireceğim</strong></summary>

n8n ve Gemini olmadan API ile ekranı başlat:

```bash
docker compose -p mhrs-modul4 -f compose.yaml -f compose.standalone.yaml up -d --build
```

[Uygulamada](http://localhost:8501) **Temel demo (anahtarsız)** seç. Bu mod eski tek mesajlı oluşturma/iptal kurallarını kullanır. AI diyalog/CRUD demosunun yerine geçmez; veri katmanının tam CRUD testlerini anahtarsız çalıştırabilirsin.

Gemini'ye geçmek için **B adımındaki üç servis komutunu** çalıştırıp C adımını tamamla. İlk kurulumda yaptığın mod seçimine göre ekranda doğru modu seç.

</details>

## 3. Kullan ve kapat

### Her açılışta

1. Docker'ı aç. Linux Docker Engine kullanıyorsan servisin çalıştığını doğrula.
2. Terminalde **proje klasörüne** geç.
3. Üç servisi başlat:

```bash
docker compose -p mhrs-modul4 -f compose.yaml -f compose.n8n.yaml up -d --build --wait
```

4. [localhost:8501](http://localhost:8501) adresini aç. Credential ve akış kurulumunu tekrar yapman gerekmez.

Mac'te alternatif: ilk kurulumdan sonra **Baslat.command** dosyasına çift tıkla. Hem yeni Compose kurulumunu hem önceki ayrı n8n kurulumunu tanır. Windows/Linux için terminal komutunu kullan.

### Canlı demo — 5 küçük deneme

| Sıra | Sohbete yaz | Tabloda bekle |
| --- | --- | --- |
| 1 · Oluştur | `Yarın Dahiliye için saat 14:00'e randevu oluştur.` | Yeni aktif satır |
| 2 · Listele | `Randevularımı göster.` | Gerçek kayıt numarası |
| 3 · Güncelle | `Dahiliye randevumun saatini 15:00 yap.` | Aynı satırda yeni saat |
| 4 · İptal | `Dahiliye randevumu iptal et.` | Aktif listeden kalkar; “İptal edilen kayıtları da göster” ile görünür |
| 5 · Tamamen sil | `Az önce iptal ettiğim Dahiliye kaydını tablodan tamamen sil.` | Veritabanından kaldırılır |

Birden fazla eşleşmede asistan hangi kaydı istediğini sorar. Eksik bilgiyi cevaplayarak tamamla. **Yeni sohbet başlat**, randevuları silmez. Aynı demo kayıtlarına dönmek için `?demo=...` içeren sayfa adresini yer işareti olarak sakla; kişisel demo adresini paylaşma.

### 24 saatlik teyit demosu

Önümüzdeki 24 saat içinde kalan boş bir saat için randevu oluştur. Örneğin saat 14:30 ise yarın Dahiliye için 14:00 seç. Streamlit'te açılır bildirim ve sağdaki **Teyit mesajları** kartı görünecek. Evet düğmesi durumu **Teyitli**, Hayır düğmesi **İptal** yapar. Randevunun bölüm veya saati değişirse yeni randevu bilgileri için teyit yeniden beklenir. Bildirim kayıtları SQLite'ta saklanır; ekran açıkken 30 saniyede bir sorgulanır. Gerçek SMS/e-posta gönderimi bu simülasyonun kapsamında değildir.

### İşin bitince kapat

Proje klasöründe:

```bash
docker compose -p mhrs-modul4 -f compose.yaml -f compose.n8n.yaml stop
```

Mac'te **Kapat.command** da kullanılabilir. Eski ayrı n8n kurulumunda ayrıca `docker stop n8n` çalıştır; Mac kapatma dosyası bunu da yapar.

**Başarı işareti:** konteynerler durur; randevular ve n8n credential'ları kalır. Sonrasında istersen Docker Desktop'ı kapat. Veriyi korumak için volume silen `down -v`, `volume rm` veya `prune --volumes` komutlarını kullanma.

## 4. Birlikte geliştirin

**Ortak kural: herkes kendi görev dalında çalışsın; ana sürümde birleştirmeyi Fırat yapsın.**

1. Göreve başlamadan `main` dalında **Fetch / Pull** yap. GitHub Desktop bu işlemleri düğmelerle sunar.
2. `bonus/hatirlatma-ayse` gibi ayrı bir **branch** aç. Branch, görevi geliştirdiğin ayrı çalışma dalıdır.
3. Değişikliği yap ve aşağıdaki testleri çalıştır. Yeni kodu uygulamada görmek için üç servis başlatma komutunu tekrar çalıştırıp tarayıcıyı yenile.
4. **Commit → Push → Create Pull Request** yap. Ne değiştiğini ve nasıl test edildiğini yaz. Pull Request, değişikliğini ortak sürüme ekleme isteğidir.
5. Fırat inceleyip testler geçince **Merge** yapsın. Herkes `main` dalına dönüp Pull etsin ve uygulamayı yeniden kursun.

### Test et

Çalışan API konteynerinde; bilgisayarına Python kurmadan:

```bash
docker compose -p mhrs-modul4 exec -T api python -m unittest discover -s tests -v
```

Docker imajında Git olmadığı için Git gerektiren bir test atlanabilir. GitHub Actions bütün testleri ve Git geçmişindeki anahtar taramasını ayrıca çalıştırır. PR'da **Checks** yeşil olmalı. Gemini/akış değiştiyse yukarıdaki 5 adımlık gerçek sohbet demosunu da dene.

<details>
<summary><strong>İsteğe bağlı: bilgisayarında Python ile test çalıştır</strong></summary>

Python 3.12 ve Git gerekir. Ana Docker kurulumu için bu bölüm zorunlu değildir.

Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m unittest discover -s tests -v
.venv\Scripts\python.exe scripts/check_secrets.py --history
```

macOS / Linux:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python scripts/check_secrets.py --history
```

Gerçek Gemini testi için aynı Python ile `scripts/ai_crud_check.py` çalıştır. Çalışan n8n/API ve API kotası gerekir; yalnızca kendi sentetik test kayıtlarını oluşturup temizler.

</details>

### n8n'i değiştiriyorsan

**Git Pull, n8n ekranındaki akışı otomatik güncellemez.**

1. Mevcut akışı yedekleyip kopyası üzerinde çalış. Ana n8n JSON'unu aynı anda tek kişi düzenlesin.
2. Kendi credential'ınla test et. System prompt değiştiyse metin dosyasını da güncelle.
3. Akışı JSON indir. Credential referanslarını, sabit anahtar/başlıkları ve sabitlenmiş test verilerini kontrol edip temizle. JSON'u GitHub dalına gönder; credential yedeği veya `.n8n` klasörü gönderme.
4. PR birleştirilince herkes dosyayı Pull edip n8n'e **Import from File** ile alsın ve kendi credential'ını seçsin.
5. Yeni kopya hazır olduğunda eskisini yayından kaldırıp yenisini yayımla. Aynı webhook yolunu kullanan iki akışı birlikte yayımlama.

Ana akış JSON'u değişirse `scripts/build_cloud_workflow.py` ile repodaki türevini de güncelle. Bu betik sunucu başlatmaz. Ayrıntılar ve hazır ekip mesajı: **[Ekip katkı rehberi](EKIP_KATKI_REHBERI.md)**.

| Alan | Başlangıç dosyası |
| --- | --- |
| Sohbet ekranı ve tablo | [app.py](../app.py) |
| CRUD kuralları ve veritabanı | [mhrs/commands.py](../mhrs/commands.py), [mhrs/service.py](../mhrs/service.py) |
| 24 saat hatırlatma ve teyit | [mhrs/reminders.py](../mhrs/reminders.py) |
| n8n Gemini akışı | [Hastane_ChatBot_Gemini_CRUD.json](../n8n/Hastane_ChatBot_Gemini_CRUD.json) |
| Testler | [tests/](../tests/) |
| Arkadaşlara kalan bonuslar | [Kalan işler](KALAN_ISLER.md) ve [bonus görevleri](BONUS_GOREVLER.md) |

Diğer ekip modülleriyle entegrasyon henüz tamamlanmadı.

## 5. Sorunu bul

| Belirti | İlk yapacağın |
| --- | --- |
| `docker` / `git` komutu bulunamadı | İlgili kurulumu tamamla; yeni terminal aç. |
| `Cannot connect to Docker daemon` / `permission denied` | Docker'ı başlat; Linux'ta kullanıcı erişimini kontrol et. |
| `no configuration file` | `compose.yaml` bulunan proje klasörüne geç. |
| `port is already allocated` | `docker ps` ile 5678/8000/8501 portunu kullanan servisi bul. Eski/yeni n8n kurulumunu aynı anda açma; volume silme. |
| Ekran var, Gemini yanıtı yok | API sağlık adresini, n8n credential/model kotasını ve akışın Publish durumunu kontrol et. |

Yeni üç servis kurulumunun durumunu ve son loglarını gör:

```bash
docker compose -p mhrs-modul4 -f compose.yaml -f compose.n8n.yaml ps
docker compose -p mhrs-modul4 -f compose.yaml -f compose.n8n.yaml logs --tail=50 api streamlit n8n
```

Yardım isterken işletim sistemini, çalıştırdığın komutu ve hata metnini paylaş. Anahtar veya token içeren kısımları çıkar. Eski ayrı n8n kurulumunun logu için `docker logs --tail=50 n8n` kullan.

<details>
<summary><strong>Geliştirici notu: mimari ve API sözleşmesi</strong></summary>

Streamlit → n8n Gemini Agent → CRUD aracı → Python API → SQLite. Tablo doğrudan API üzerinden veritabanından okunur. Yeni Compose kurulumunda n8n aracı mevcut `host.docker.internal:8000` adresini Docker ağındaki `api` takma adıyla çözer; host portuna çıkmaz.

`POST /v1/commands` örneği:

```json
{
  "session_id": "demo-owner-123",
  "command": {
    "action": "create",
    "department": "Dahiliye",
    "date": "2099-12-20",
    "time": "14:00"
  }
}
```

İşlemler: `create`, `list`, `update`, `cancel`, `delete`. Hedef: `appointment_id` veya bölüm/tarih/saat filtreleri. Güncelleme: `changes: {"time":"15:00"}`. İptal kayıtları için `include_cancelled:true`. Birden fazla eşleşmede `ambiguous_target` döner; satır değiştirilmez. Demo oturumu kimliği gerçek hasta kimlik doğrulaması değildir.

</details>

### Ayrıntılı belgeler

| Konu | Belge |
| --- | --- |
| Sunumda söyleyeceklerin ve denemeler | [Canlı sunum demosu](SUNUM_DEMOSU.md) |
| Ekip kurulumu, görev dağılımı ve PR | [Ekip katkı rehberi](EKIP_KATKI_REHBERI.md) |
| Anahtarlar ve paylaşılmayacak dosyalar | [Anahtar güvenliği](ANAHTAR_GUVENLIGI.md) |
| Yapılan testler ve sınırları | [Doğrulama kaydı](DOGRULAMA.md) |
| Önceki ayrı n8n kurulumu | [Başlat/kapat rehberi](BASLAT_KAPAT.md) |

**Şimdi:** kendi işletim sisteminin kurulum bölümünü aç.
