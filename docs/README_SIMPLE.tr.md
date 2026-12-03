[English](../README_SIMPLE.md) | **Türkçe**

# Kuantum Dünyasını Hiç Bilmeyenler İçin Rehber

> *"Bir şeyi basit anlatamıyorsan, tam anlamamışsın demektir."* — Albert Einstein

Kuantum fiziği genelde karmaşık denklemlerin ve felsefi tartışmaların arkasına saklanır. Bu rehberde tek bir matematik önkoşulu olmadan, günlük hayattan benzetmelerle **bu projenin ne yaptığını, 7 büyük kuantum yorumunun ne dediğini ve bilgisayar ortamında yaptığımız 8 deneyden (Faz 0–8) çıkan gerçek sonuçları** adım adım göreceksin.

---

## 1. Bu Proje Nedir? (5 Köprü Metaforu)

Düşün ki 5 farklı mühendis sana aynı nehri geçmek için **5 farklı köprü tasarımı** getiriyor. Hepsi kâğıt üzerinde *"Benim tasarımım sağlam, diğerleri eksik"* diye tartışıyor. Sadece konuşarak kimin haklı olduğunu bulabilir misin? Hayır. Yapman gereken şey bellidir: **5 köprüyü de inşa edip üzerlerinden gözü bağlı kamyonlar geçirmek ve hangisinin nerede esnediğini ölçmek.**

Fizikçiler de yaklaşık 100 yıldır aynı şeyi tartışıyor: Kuantum denklemleri kusursuz çalışıyor ama *"Gerçekte arka planda ne oluyor?"* sorusuna 5 farklı yanıt veriliyor (**Kopenhag, Everett/Çoklu Dünyalar, Bohm, GRW, QBism**).

Biz bu projede sadece felsefe yapmak yerine:
1. **5 ayrı dijital evren** kurduk (her yorum için bir fizik motoru).
2. Bu evrenlerin içine **gözü bağlı yapay zekâ ajanları** (neyin doğru olduğunu önceden bilmeyen, sadece deneyip öğrenen ajanlar) koyduk.
3. Ajanların hile yapmadığından emin olmak için **Sıfır-Döngüsellik (Zero-Circularity) Denetimi** yaptık (Faz 0 AST denetimi: `PASSED` — yani ajanların koduna cevabı gizlice yazmadık).
4. Sonra ajanlara 5 zorlu fizik testi verdik ve kimin hangi temel fizik kuralından vazgeçmek zorunda kaldığını ölçtük.

---

## 2. Sıfırdan Çift Yarık Deneyi

Kuantum tuhaflığını anlamanın en kolay yolu, ünlü **Çift Yarık Deneyi**dir. Önünde iki ince dikey yarık bulunan bir duvar, onun arkasında da bir hedef perde olduğunu hayal et:

1. **Bilyelerle atış yaparsan (Klasik Parçacık):** Sağ yarıktan geçenler sağda, sol yarıktan geçenler solda toplanır. Perdede **2 adet çizgi** görürsün.
2. **Su dalgası gönderirsen (Klasik Dalga):** Dalga iki yarıktan aynı anda geçer, öbür tarafta iki yeni dalga oluşur ve bunlar birbirine çarpar. Tepeler tepeyle karşılaşınca güçlenir, tepe çukurla karşılaşınca birbirini siler. Perdede çoklu **aydınlık-karanlık çizgiler (Girişim Deseni — *Interference Pattern*)** oluşur. *(Girişim: İki dalganın üst üste binip birbirini güçlendirmesi veya yok etmesi olayıdır.)*
3. **Elektronları tek tek fırlatırsan (Kuantum Şoku!):** Makineli tüfekle tek tek bilye atar gibi elektronları teker teker atıyorsun. Beklentin 2 çizgi görmektir. Ama yüzlerce elektron attıktan sonra perdede **su dalgası gibi girişim deseni** çıkar! Sanki tek bir elektron aynı anda *iki yarıktan birden* geçip kendisiyle çarpışmıştır.
4. **Yarıklara kamera/dedektör koyarsan:** *"Hangi yarıktan geçtiğini göreceğim!"* deyip yarığın başına bir dedektör koyduğun anda elektron utangaçlaşır: Girişim deseni anında kaybolur ve perdede yine **2 basit bilye çizgisi** belirir!

İşte bütün kavga şu tek sorudan çıkar: **Bakmadığımızda dalga gibi davranan bu elektron, baktığımızda neden aniden bilyeye dönüşüyor?**

---

## 3. 5 Kuantum Yorumu (Hiç Bilmeyenler İçin)

 Aynı Çift Yarık deneyine 5 büyük kuantum yorumu bambaşka açıklamalar getirir:

### 1) Kopenhag Yorumu — *"Sorma, Sadece Ölç"*
* **Çift yarıkta ne der?** Elektron yarıktan geçerken nerede olduğunu sormak anlamsızdır; o sadece bir olasılık bulutudur. Dedektörle baktığın anda **Dalga Fonksiyonu Çöküşü** *(Wavefunction Collapse: Olasılık bulutunun tek bir somut sonuca kilitlenmesi)* gerçekleşir ve elektron tek bir noktada belirir.
* **Günlük benzetme:** Kapalı bir zarın kaç geldiğini sormak gibidir; kapağı açtığın an bir sayıya dönüşür.

### 2) Everett (Çoklu Dünyalar) Yorumu — *"Hepsi Birden Oluyor"*
* **Çift yarıkta ne der?** Çöküş diye bir şey yoktur! Elektron iki yarıktan da geçer. Sen dedektörle baktığında evren ikiye ayrılır: Bir evrende elektronu sol yarıkta gören "sen" varsındır, paralel diğer evrende ise elektronu sağ yarıkta gören "diğer sen" vardır.
* **Günlük benzetme:** Bir yol ayrımında sağa mı sola mı döneceğine karar veremediğinde, iki yöne de giden iki kopyanın oluşması gibidir.

### 3) Bohm (Pilot Dalga) Yorumu — *"Görünmez Sörf Tahtası"*
* **Çift yarıkta ne der?** Elektron her zaman gerçek bir bilyedir ve tek bir yarıktan geçer. Ama onu yönlendiren görünmez bir **Pilot Dalga** *(Pilot Wave: Parçacığa hangi yoldan gideceğini fısıldayan görünmez kılavuz dalga)* iki yarıktan birden geçer ve elektronu girişim desenine doğru iter.
* **Günlük benzetme:** Okyanustaki bir sörfçü (elektron) tek bir noktadadır ama altındaki dev dalga tüm kıyıya yayılıp sörfçünün rotasını çizer.

### 4) GRW (Kendiliğinden Çökme) Yorumu — *"Doğal Sabırsızlık"*
* **Çift yarıkta ne der?** Elektronlar tek başınayken dalga gibi yayılabilir ama doğa büyük kalabalıklara izin vermez. Parçacık sayısı arttıkça sistem **kendiliğinden, rastgele bir anda çöker** (*Spontaneous Collapse: Gözlemci olmasa bile doğanın kendi kendine olasılıkları tek bir gerçeğe sıkıştırması*). Bir dedektör milyarlarca atomdan oluştuğu için elektron ona değdiği an çöküş kaçınılmaz olur.
* **Günlük benzetme:** Tek bir iskambil kâğıdını dik tutabilirsin ama 1000 kâğıdı üst üste koyduğunda kimse dokunmasa bile kule kendi kendine devrilir.

### 5) QBism (Kuantum Bayesçilik) — *"Bu Senin Kişisel Bahsin"*
* **Çift yarıkta ne der?** Dalga fonksiyonu evrende fiziksel bir nesne değildir; sadece **senin zihnindeki bilgi ve bahis oranıdır**. Dedektöre baktığında evren değişmez, sadece yeni bilgi öğrendiğin için kendi tahminini güncellersin.
* **Günlük benzetme:** Hava durumu haritasındaki "%70 yağmur" yazısı gökyüzündeki gerçek bir bulut değil, meteoroloğun elindeki veriye göre yaptığı bir bahistir.

---

## 4. Yaptığımız 5 Deney (Adım Adım)

Şimdi dijital laboratuvarımıza giriyoruz. Her deneyde önce günlük metaforu, sonra gerçek fiziği, ardından bilgisayarlarımızdan çıkan **birebir doğrulanmış sonuçları** göreceksin:

### Faz 1: Çoklu Dünyalar Evreninde Nasıl Bahis Oynanır? (Born Kuralı Keşfi)
* **Metafor:** İki kopyana bölüneceğini bilseydin (bir kopyan zengin, bir kopyan fakir olacak), yazı-tura için kaç para bahis oynardın?
* **Gerçek Fizik:** Kuantumda bir sonucun çıkma ihtimaline **Born Kuralı** (olasılığın, dalga genliğinin karesiyle $`\cos^2(\theta/2)`$ şeklinde hesaplanması) denir. Çoklu Dünyalar yorumunda her iki sonuç da gerçekleştiği için eleştirmenler *"Ajanlar dalları düz sayıp her şeye 50-50 (`1/2`) şans vermeli"* der. Biz ajanlara **Sembolik Regresyon** *(Symbolic Regression: Veriden kendi matematik formülünü sıfırdan keşfeden yapay zekâ)* uyguladık.
* **Çıkan Sonuç:**
  * Ajanlar dalları dümdüz saydığında (`naive_branch_counting`) gerçekten **`1/2`** formülüne saplandılar (Born hatası `0.09563`).
  * Ancak evrenin simetrisini (**Zurek Envariance** ve **Deutsch-Wallace** kurallarını) açtığımız anda ajanlar dışarıdan hiçbir formül verilmeden **`cos(theta/2)**2`** yani tam **Born Kuralını** keşfettiler! (Hata payı sadece `0.00006` — `0.00008`; 5 farklı tohumla yapılan istatistik testinde fark tesadüf olamayacak kadar kesin: `p = 3.943e-08`).
  * Zaman tutarlılığını kapattığımızda (`use_diachronic=False`) ajanlar tekrar `1/2` değerine çöktü; değişim simetrisini kapattığımızda (`use_symmetry=False`) ise `1 - sin(theta/2)**6.9051` gibi bozuk bir kurala saptılar.

### Faz 2: Çevre İspiyonculuğu ve Klasik Dünyanın Doğuşu (Kuantum Darwinizmi)
* **Metafor:** Bir sırrı sadece 1 kişiye söylersen gizli kalır; ama odadaki 100 kişiye birden fısıldarsan artık herkes o gerçeği bilir ve sır "nesnel gerçekliğe" dönüşür.
* **Gerçek Fizik:** **Kuantum Darwinizmi** *(Quantum Darwinism: Çevredeki foton ve hava moleküllerinin bir sistemin bilgisini kopyalayıp her yere yayması)* sayesinde masalar, sandalyeler aynı anda iki yerde görünmez. Sistemin bilgiyi çevreye aktardığı sabit eksene **Pointer Bazı** *(Pointer Basis: Çevrenin bozamadığı, hayatta kalan kararlı durum ekseni)* denir.
* **Çıkan Sonuç:**
  * Çevreyle etkileşim kapalıyken (`g = 0`) çevre parçacıkları sistem hakkında **sıfır bilgi** taşıdı (`0.0000` hizalanma).
  * Etkileşim gücü kritik eşik olan **`g_c = 0.05`** değerini geçtiği anda çevre bir anda sistemin kopyalarını çıkarmaya başladı.
  * `g = pi/4` noktasında Pointer ekseniyle hizalanma **`1.0000`** (kusursuz sadakat `1.0000`) oldu; ekseni döndürdüğümüzde bile ajanlar yeni ekseni **`1.0000`** doğrulukla buldu.

### Faz 3: Wigner'in Arkadaşı ve Mantık Çatışması (Frauchiger-Renner Paradoksu)
* **Metafor:** Bir dedektif kilitli odadaki asistanına telefon açıyor. Asistan *"İçeride yazı geldi"* diyor. Ama dedektif odanın tamamını bir kuantum kutusu gibi ölçünce asistanın hem yazı hem tura görmüş süperpozisyonda olduğunu buluyor! İki gözlemci aynı anda nasıl haklı olabilir?
* **Gerçek Fizik:** **Wigner'in Arkadaşı / Frauchiger-Renner Paradoksu**, gözlemcinin kendisi de kuantum kurallarına uyarsa mantıksal çelişki doğacağını gösterir. Biz bunu **Kripke Mantık Doğrulayıcısı** *(Kripke Model Checker: Farklı olası dünyalarda mantık kurallarının bozulup bozulmadığını kontrol eden matematiksel hakem)* ile test ettik.
* **Çıkan Sonuç:**
  * Tam kuantum kuralları altında çelişkili olayın olasılığı tam **`1/12`** (`0.083333`) çıktı.
  * Hakemimiz her yorumun ayakta kalmak için hangi kutsal fizik kuralından feragat ettiğini yakaladı:
    * **Everett:** Tekil Sonuç (`S`) kuralından vazgeçer (*"Tek bir sonuç yok, hepsi oldu"*).
    * **GRW** ve **Kopenhag (Arkadaş kesimi):** Üniterlik (`Q`) yani dalganın kesintisiz evriminden vazgeçer. *(GRW içinde parçacık sayısı `N_c = 13.86` değerini geçtiği an girişim kendiliğinden ölür; gürültü `gamma_c = 0.5` değerinde Wigner'in en iyi stratejisi değişir).*
    * **Bohm:** Hafıza Kararlılığı (`M`) kuralından vazgeçer.
    * **QBism:** Ajanlar Arası Tutarlılık (`C`) kuralından vazgeçer (*"Senin gerçeğin senin, benimki benim"*).
  * Ayrıca QBism ajanlarının kendi **SIC-POVM** bahis ağında belirsizliği (entropiyi) `3.2581` seviyesinden `1.9309` seviyesine düşürdüğünü, **Urgleichung** tutarlılık denklemini `2.78e-16` hatayla öğrendiğini ve kuralı ihlal edenlerin rakiplerine `0.2500` (%25) garanti kâr (**Dutch-Book** — *her durumda kaybeden bahis tuzağı*) kaptırdığını ölçtük.

### Faz 4: Gecikmeli Seçim Kuantum Silgisi ve Bohm Yörüngeleri
* **Metafor:** Bir futbol maçını kaydettin. Maç bittikten sonra hakem *"Golü iptal ettim"* derse sahadaki oyuncular geçmişe gidip golü atmamış gibi davranabilir mi? Hayır! Ama izlediğin özet görüntülerden golleri seçip ayırırsan bambaşka bir hikâye görebilirsin.
* **Gerçek Fizik:** **Englert Tamamlayıcılık İlkesi** (bir parçacığın hem hangi yarıktan geçtiğini bilip `D` hem de dalga girişimi `V` görmenin imkânsız olması; $`V^2 + D^2 = 1`$) kuantumun temel sınırıdır. **Kuantum Silgisi** *(Quantum Eraser: Hangi yarıktan geçildiğini kaydeden bilgiyi sonradan silerek girişimi geri getirme deneyi)* geçmişi değiştiriyor gibi görünür.
* **Çıkan Sonuç:**
  * Tüm dedektör ayarlarında $`V^2 + D^2 = 1`$ yasası neredeyse sıfır sapmayla doğrulandı (maksimum sapma: **`4.44e-16`**).
  * Sonradan silme işlemi yapıldığında toplam perdede girişim hâlâ sıfırdır (`0.000`); yani **gelecekten geçmişe sinyal göndermek imkânsızdır** (`True`, iz uzaklığı **`1.67e-16`**). Sadece `+` ve `-` etiketli alt gruplara bakıldığında girişim (`V_erased = 1.000`) ortaya çıkar.
  * GRW evreninde parçacık sayısı `N=80` değerine çıktığında kendiliğinden çöküş bu silinmiş girişimi bile `0.0183` seviyesine kadar bastırır.
  * Bohm evreninde simüle ettiğimiz **24 adet Bohm yörüngesinin hiçbiri birbiriyle kesişmedi** (`True` — *Pilot dalga parçacıkları asla çarpıştırmaz*).

### Faz 5: Uzaktan Hayaletimsi Etki ve Şampiyon Ajanlar (Bell/CHSH Testi)
* **Metafor:** İki ayrı odada oturan Alice ve Bob, birbirleriyle hiç konuşmadan hakemin sorduğu rastgele sorulara aynı anda uyumlu cevaplar vermek zorunda olan bir oyun oynuyor. Klasik dünyada ne kadar iyi taktik kurarlarsa kursunlar kazanma şansları **%75** sınırını geçemez.
* **Gerçek Fizik:** **Bell / CHSH Eşitsizliği** (evrenin "yerel" yani ışıktan hızlı haberleşmeyen klasik kurallarla açıklanıp açıklanamayacağını ölçen $`S \le 2.0`$ puan sınırı) kuantumun en ünlü testidir. Kuantum mekaniği bu skoru **Tsirelson Sınırı** olan $`S = 2\sqrt{2} \approx 2.8284`$ değerine (yani **%85.4** kazanma oranına) çıkarabilir.
* **Çıkan Sonuç:**
  * Klasik (yerel gizli değişkenli) 16 stratejinin tamamı **`S = 2.0000`** puanında (**%75** kazanma oranı) tıkandı.
  * Türevlenebilir **Adam** yapay zekâ ajanlarımız ise en iyi ölçüm açılarını kendi başlarına keşfederek **`S = 2.8284`** skoruna (**%85.36**, yani **~%85.4** kazanma oranına) ulaştı!
  * GRW evreninde sistem büyüdükçe kendiliğinden çöküş bu kuantum avantajını eritti ve **`N_Bell = 6.93`** ölçeğinde (ilk tam sayı adımı **`N = 7`**) skor tekrar klasik sınır olan `2.0` değerinin altına düştü (`1.7155`).
  * Hakemimiz bu deneyde de her yorumun ödediği bedeli yazdı: **Bohm** ve **GRW** *Yerellikten (`L`)* (uzaktan anlık etki var), **Everett** *Tekil Sonuçtan (`S`)*, **Kopenhag** ve **QBism** ise ölçüm öncesi *Gerçekçilikten (`R`)* vazgeçti.

---

## 5. Bu Proje Gerçekte Ne İşe Yarar?

Bu proje sadece soyut bir fizik merakı değildir; gerçek dünyada somut faydaları vardır:

1. **Kuantum Bilgisayarlarda Hata Kaynağını Bulmak:** Faz 2 içindeki *Kuantum Darwinizmi* ve Faz 5 içindeki *GRW çöküş ölçeği (`N_Bell = 6.93`)*, bir kuantum çipinin dış dünyayla ne kadar etkileştiğinde hesaplama gücünü (dolanıklığı) kaybedeceğini önceden tahmin etmemizi sağlar.
2. **Kırılamayan Kuantum Şifreleme Güvenliği:** Faz 5 içindeki Bell/CHSH testini (`S = 2.8284` vs `2.0000`) geçen ajanlar gibi, kuantum iletişim hatlarında da araya bir dinleyici girip girmediği `S` skorunun `2.0` değerinin altına düşmesinden anında anlaşılır.
3. **Yapay Zekânın Fizik Yasası Keşfi (Sembolik Regresyon):** Faz 1 bölümünde gördüğümüz gibi, ajanlara cevabı vermeden sadece simetri kuralları verildiğinde `cos(theta/2)**2` gibi temel doğa yasalarını veriden kendilerinin keşfetmesi, yeni fizik ve kimya yasaları bulmada kullanılabilir.
4. **Hatalı / Tutarsız Yapay Zekâ Kararlarını Yakalamak:** QBism deneyindeki *Dutch-Book* testi, olasılık tahminleri birbiriyle çelişen bir yapay zekânın finansal veya stratejik kararlarda nasıl kesin zarara (`0.2500`) uğrayacağını ölçen bir tutarlılık denetimi sunar.
5. **Eğitim ve Görsel Sezgi Kazandırmak:** Soyut denklemleri interaktif laboratuvara, 3B videolara ve Kripke mantık tablolarına dönüştürerek kuantum mekaniğini lise/üniversite öğrencileri ve meraklılar için dokunulabilir hale getirir.

---

## 6. Her Terimin Basit Sözlüğü

| Terim | Basitçe Ne Demek? | Hangi Deneyde Test Ettik? |
| :--- | :--- | :--- |
| **Girişim Deseni** *(Interference)* | İki dalganın üst üste binip bazı yerlerde birbirini büyütmesi, bazı yerlerde yok etmesiyle oluşan çizgili desen. | Faz 4 (Çift Yarık) |
| **Dalga Fonksiyonu Çöküşü** | Bir parçacığın tüm olası konumlarının, ölçüm yapıldığı an tek bir noktaya kilitlenmesi. | Faz 1, Faz 3, Faz 4 |
| **Sıfır-Döngüsellik** *(Zero-Circularity)* | Yapay zekâ ajanının cevabı kodun içinden gizlice kopya çekmeden sıfırdan öğrenmesi. | Faz 0 (AST Denetimi) |
| **Born Kuralı** | Kuantumda bir olayın gerçekleşme ihtimalini dalga genliğinin karesiyle ($`\cos^2(\theta/2)`$) veren temel formül. | Faz 1 |
| **Sembolik Regresyon** | Sayısal verilerden insan gibi temiz bir matematiksel formül çıkaran yapay zekâ yöntemi. | Faz 1 |
| **Kuantum Darwinizmi** | Bir cismin bilgisinin çevreye (fotonlara, havaya) kopyalanarak herkesin göreceği "nesnel gerçekliğe" dönüşmesi. | Faz 2 |
| **Pointer Bazı** | Çevrenin sürekli çarpmasına rağmen bozulmadan hayatta kalabilen kararlı fiziksel durumlar. | Faz 2 |
| **Kripke Doğrulayıcısı** | Farklı yorumların aynı anda hangi temel mantık/fizik kurallarını bozduğunu kontrol eden matematiksel hakem. | Faz 3 |
| **Dutch-Book** | Birinin olasılık tahminleri tutarsız olduğu için, ne olursa olsun kesin para kaybedeceği bahis tuzağı. | Faz 3 (QBism) |
| **Englert Tamamlayıcılığı** | Parçacığın hangi yoldan gittiğini bilmek (`D`) ile dalga deseni görmek (`V`) arasındaki keskin denge ($`V^2 + D^2 = 1`$). | Faz 4 |
| **Kuantum Silgisi** | Hangi yarıktan geçildiğini kaydeden bilgiyi sonradan silerek alt gruplarda girişim desenini geri getirme numarası. | Faz 4 |
| **Bohm Yörüngesi** | Görünmez bir pilot dalganın yönlendirdiği parçacığın, diğer yollarla hiç kesişmeden izlediği gerçek rota. | Faz 4 |
| **Bell / CHSH Testi** | Evrenin klasik kurallarla (%75 / `S = 2`) mı yoksa kuantum dolanıklığıyla (%85.4 / `S = 2.8284`) mı işlediğini ölçen oyun. | Faz 5 |
| **Tsirelson Sınırı** | Kuantum fiziğinin Bell oyununda ulaşabileceği en yüksek teorik skor ($`2\sqrt{2} \approx 2.8284`$). | Faz 5 |
| **Bayesçi / Occam Puanlama** | RQM ve Süperdeterminizm dahil 7 yorumu sadelik ve test edilebilirlik açısından kıyaslar: $`w_f^* = 0.2342`$ altında Everett, üstünde GRW öne geçer. | Faz 6–7 |
| **Leggett–Garg & GRW Sınırları** | Zamansal korelasyonu ($`K_3 = 1.5`$) ve gerçek deney sınırlarını test eder: Adler 2007 elenirken GRW 1986 yaşar (`%44.85` uzay), eşik `0.2615` olur. | Faz 8 |

---

## 7. 5 Dakikada Kendin Keşfet

Bu projeyi sadece okuyarak değil, dokunarak ve izleyerek de keşfedebilirsin:

* **Görsel Sunum Slaytları:** Adım adım hikâyeleştirilmiş Türkçe slaytlar için [../slides/index_tr.html](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/index_tr.html) (veya İngilizce için [../slides/index.html](https://metehanyilmaz0.github.io/quantum-agent-interpretations/slides/)) dosyasını tarayıcında aç.
* **İnteraktif Laboratuvar (Çevrimdışı):** Kurulum yapmadan doğrudan deney sonuçlarıyla oynamak için [../lab_ui/index.html](https://metehanyilmaz0.github.io/quantum-agent-interpretations/lab_ui/) dosyasını tarayıcında aç.
* **Canlı Deney Sunucusu:** Kendi bilgisayarında canlı deneyler çalıştırmak için terminalde şu komutu çalıştır:
  ```bash
  python lab_server.py
  ```
* **3B Deney Animasyonu:** Çift yarık, Bohm yörüngeleri ve Bell deneyinin 3 boyutlu görselleştirmesini izlemek için [../video_3d/output/quantum_experiments_3d.mp4](https://metehanyilmaz0.github.io/quantum-agent-interpretations/video_3d/output/quantum_experiments_3d.mp4) videosunu aç.
* **Teknik ve Akademik Dokümantasyon:** Tüm kod mimarisi, test komutları ve teknik detaylar için Türkçe ana [./README.tr.md](./README.tr.md) dosyasına göz at.
