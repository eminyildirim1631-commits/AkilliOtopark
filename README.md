# 🅿️ Akıllı Otopark Sistemi

Sabit bir kameranın görüntüsünden otoparktaki **boş ve dolu yerleri** otomatik bulan, Python ve OpenCV ile yazılmış bir görüntü işleme projesi.

![Programın çalışması](resimler/demo.gif)

🟩 Boş yer  🟥 Dolu yer  🟨 İçinde hareket var, karar bekletiliyor

## İçindekiler

- [Ne işe yarar?](#ne-işe-yarar)
- [Nasıl çalışır?](#nasıl-çalışır)
- [Kurulum](#kurulum)
- [Kullanım](#kullanım)
- [Dosya yapısı](#dosya-yapısı)
- [Doğruluk testi](#doğruluk-testi)
- [Sınırlar](#sınırlar)

## Ne işe yarar?

Otoparklarda sürücüler boş yer bulmak için dolaşır. Her park yerine ayrı sensör takmak yerine bu proje tek bir kamerayla:

- her park yerinin boş mu dolu mu olduğunu gösterir,
- toplam boş yer sayısını yazar,
- hangi yerin ne zaman dolup boşaldığını `cikti/kayit.csv` dosyasına kaydeder,
- kamera yerinden biraz oynasa bile görüntüyü düzeltip çalışmaya devam eder.

Alışveriş merkezi, okul, hastane ya da site otoparkı gibi kameranın sabit durduğu yerler için düşünülmüştür.

## Nasıl çalışır?

**Temel fikir:** Boş park yeri düz asfalttır, görüntüde ayrıntısı azdır. Araba gelince cam, kapı ve gölge yüzünden çok sayıda kenar oluşur. Program bu ayrıntının oranını ölçer.

```mermaid
flowchart TD
    A[Kameradan kare al] --> B[ORB ile hizala]
    B --> C[Griye çevir, Gauss filtresi uygula]
    C --> D[Uyarlamalı eşikleme]
    B --> E[MOG2 ile hareketi bul]
    D --> F[Her yerde beyaz piksel oranını ölç]
    F --> G{"Yerde hareket var mı?"}
    E --> G
    G -- Evet --> H[Bekle, eski durumu koru]
    G -- Hayır --> I{"Oran yüzde 3'ten büyük mü?"}
    I -- Evet --> J[DOLU]
    I -- Hayır --> K[BOŞ]
```

### 1. Görüntüyü hazırlama

Kare griye çevrilir, çünkü karar için renge gerek yoktur. Gauss filtresi asfalttaki küçük gürültüyü azaltır.

![Gri ve Gauss](resimler/gri.jpg)

### 2. Uyarlamalı eşikleme ve karar

Her piksel kendi çevresinin ortalamasıyla karşılaştırılır. Ayrıntılar beyaz, düz alanlar siyah olur. Tek bir sabit eşik ışık değişince bozulur, uyarlamalı eşik ise yavaş ışık değişimlerinden az etkilenir.

Sonra her park yerindeki beyaz piksel oranı hesaplanır:

```
oran = beyaz piksel sayısı / park yerindeki toplam piksel
oran > 0.03  ->  DOLU
```

Boyalı çizgiler sayılmasın diye her park yerinin kenarlarından %12 pay bırakılır.

![Eşikleme](resimler/esikleme.jpg)

### 3. Hareket algılama

MOG2 sabit arka planı öğrenir ve ona uymayan pikselleri hareket olarak işaretler. Park yerinde hareket varsa karar verilmez. Böylece oradan geçen bir yaya yeri dolu göstermez. Hareket bittikten sonra da durumun değişmesi için aynı sonucun 12 kare üst üste çıkması gerekir.

![Hareket](resimler/hareket.jpg)

### 4. Park çizgilerini bulma

Canny kenarları, Hough dönüşümü bu kenarlardaki düz çizgileri bulur. Boş otopark görüntüsünde iki dik çizginin arası park yeri sayılır. Örnek otoparktaki 12 yer böyle çıkarılmıştır.

![Canny ve Hough](resimler/kenar.jpg)

### 5. Kamera kaymasını düzeltme

Kamera oynarsa işaretli yerler gerçek yerlerle çakışmaz ve sonuç bozulur. ORB, o anki kare ile referans görüntüdeki ortak noktaları eşleştirir. RANSAC yanlış eşleşmeleri eler ve görüntü eski yerine oturtulur.

| Hizalama açık | Hizalama kapalı |
|---|---|
| ![Açık](resimler/hizalama_acik.jpg) | ![Kapalı](resimler/hizalama_kapali.jpg) |
| Yerler doğru | Çizgiler yerlerin içine girdiği için hepsi dolu görünüyor |

### 6. Derin öğrenme ile tanıma

Hazır eğitilmiş MobileNet-SSD modeli gerçek fotoğraf ve kamera görüntüsünde araba, otobüs, motosiklet, bisiklet ve insanı tanır. Bu ek bir özelliktir, doluluk kararına karışmaz.

## Kurulum

Python 3 gerekir. Proje Python 3.13 ile denenmiştir. Yeşil **Code** düğmesinden **Download ZIP** ile indirip klasörün içinde şunları çalıştır:

```
pip install -r requirements.txt
python main.py
```

Model ve örnek video depoda hazırdır, ayrıca bir şey indirmek gerekmez.

## Kullanım

| Komut | Ne yapar? |
|---|---|
| `python main.py` | Örnek videoyla sistemi çalıştırır |
| `python arac_tani.py` | Kamerada araç ve insan tanır |
| `python arac_tani.py --resim foto.jpg` | Bir fotoğrafta araç ve insan tanır |
| `python yer_isaretle.py` | Park yerlerini fareyle düzenler |
| `python test.py` | Doğruluğu ölçer |

### Kısayollar

Otopark penceresi seçiliyken küçük harfle basılır.

| Tuş | İşlev |
|---|---|
| `1` - `5` | Sonuç, gri, eşikleme, hareket, kenar görünümü |
| `Boşluk` | Duraklat / devam |
| `h` | Hizalamayı aç / kapat |
| `+` `-` | Dolu sınırını değiştir |
| `d` | O anki karede SSD ile araç ve insan ara |
| `r` | Ekran görüntüsü kaydet |
| `q` | Çıkış |

### Kendi otoparkınla kullanma

1. Kamerayı sabitle ve otopark **boşken** şunu çalıştır:
   ```
   python yer_isaretle.py --kaynak 0 --ad masa
   ```
2. `Boşluk` ile görüntüyü al. Yerleri fareyle çiz ya da `o` ile otomatik buldur, `s` ile kaydet.
3. Sistemi başlat:
   ```
   python main.py --kaynak 0 --ad masa
   ```

Işığa ve kameraya göre `otopark/ayarlar.py` içindeki `DOLU_SINIRI` değerini ayarlamak gerekebilir.

## Dosya yapısı

```
AkilliOtopark/
├── main.py               Ana program
├── yer_isaretle.py       Park yerlerini işaretleme aracı
├── arac_tani.py          SSD ile araç ve insan tanıma
├── test.py               Doğruluk testi
├── ornek_video_uret.py   Örnek videoyu üreten kod
├── otopark/
│   ├── ayarlar.py        Bütün ayarlar
│   ├── tespit.py         Boş / dolu kararı (Gauss, uyarlamalı eşikleme)
│   ├── hareket.py        Hareket algılama (MOG2, morfoloji)
│   ├── hizalama.py       Kamera kayması (ORB, RANSAC)
│   ├── cizgi.py          Park çizgileri (Canny, Hough)
│   ├── arac_tanima.py    Derin öğrenme (MobileNet-SSD)
│   └── sistem.py         Parçaları birleştirir ve ekrana çizer
├── model/                MobileNet-SSD dosyaları
├── veri/                 Örnek video ve park yerlerinin konumları
├── resimler/             Bu sayfadaki görseller
└── cikti/                Kayıtlar ve ekran görüntüleri
```

## Doğruluk testi

`test.py`, örnek videodaki 12 yerin her karedeki durumunu gerçek durumla karşılaştırır. Videoda ışık değişimi, yürüyen bir yaya ve 30. saniyede kamera kayması vardır.

| | Doğruluk |
|---|---|
| Hizalama açık | **%98,8** |
| Hizalama kapalı | %87,1 |

Hizalama açıkken görülen hatalar arabaların park ettiği ve çıktığı anlardadır, çünkü sistem hareketin bitmesini bekler.

## Sınırlar

- Örnek video bilgisayarda üretilmiş bir animasyondur. Doğruluk oranları yalnızca bu video içindir, gerçek otoparkta ölçüm yapılmamıştır.
- Sert gölge, yağmur, kar ve gece görüntüsü sonucu bozabilir.
- Asfalta yakın renkteki arabalar az kenar verir. Örnekteki siyah arabanın oranı yaklaşık %5'tir.
- SSD modeli animasyondaki, tepeden görünen arabaları tanımaz.

## Kaynaklar

- [OpenCV belgeleri](https://docs.opencv.org/4.10.0/)
- [MobileNet-SSD modeli (chuanqi305)](https://github.com/chuanqi305/MobileNet-SSD)
- Turkcell Geleceği Yazanlar OpenCV eğitimi
