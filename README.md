# 🎧 Spotify Music Analysis

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-2.x-150458?logo=pandas&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.x-F7931E?logo=scikitlearn&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-interaktif-3F4F75?logo=plotly&logoColor=white)
![SciPy](https://img.shields.io/badge/SciPy-stats-8CAAE6?logo=scipy&logoColor=white)
![Tests](https://github.com/FerhatAkyuz/spotify-music-analysis/actions/workflows/tests.yml/badge.svg)
![License](https://img.shields.io/badge/license-MIT-green)

## 👋 Merhaba!

Müzik dinlerken hep şunu merak ederdim: Bir şarkıyı "rap" ya da "EDM" yapan şey ne? Neden bazı şarkılar milyonlarca kez dinlenirken bazıları hiç dinlenmiyor? Eski şarkılar gerçekten daha mı "neşeliydi"?

Spotify her şarkı için dans edilebilirlik, enerji, pozitiflik gibi **ses özellikleri** hesaplıyor. Bu projede 28 bin şarkının bu özelliklerini kullanarak hem bu soruları cevapladım hem de üç şey **inşa ettim**:

- 🔎 **Şarkı öneri motoru:** Bir şarkı ver, ses olarak en çok benzeyen şarkıları bulsun.
- 🤖 **Tür tahmin modeli:** Sadece sese bakarak şarkının türünü tahmin etsin.
- 🗺️ **Müzik haritası:** Türleri unutup sadece sese bakınca şarkılar nasıl gruplanıyor?

Hepsini tarayıcıda açılan **interaktif bir dashboard**'da birleştirdim.

Bu projede kosinüs benzerliğini, K-Means ve PCA'yı, Random Forest ile sınıflandırmayı, etki büyüklüğünü ve Plotly ile interaktif görselleştirmeyi öğrendim.

Önerin ya da geri bildirimin varsa issue açman veya bana yazman beni çok mutlu eder. 🙌

---

## ✨ İnteraktif Dashboard

[`docs/index.html`](docs/index.html) dosyasını indirip tarayıcıda açabilirsin. Listeden bir şarkı seç, benzer şarkıları gör; müzik haritasında noktaların üzerine gelip şarkı adlarını incele.

![İnteraktif dashboard](reports/figures/interactive_preview.png)

## 📊 Özet Dashboard

![Dashboard](reports/figures/00_dashboard.png)

---

## 📌 İçindekiler

- [Veri Seti](#-veri-seti)
- [Öne Çıkan Bulgular](#-öne-çıkan-bulgular)
- [Kurulum ve Kullanım](#-kurulum-ve-kullanım)
- [Öneri Motoru](#-öneri-motoru)
- [Tür Tahmini](#-tür-tahmini)
- [Müzik Haritası](#️-müzik-haritası)
- [Proje Yapısı](#-proje-yapısı)
- [Grafikler](#-grafikler)
- [Testler](#-testler)
- [Sınırlılıklar](#️-sınırlılıklar)

---

## 🗂 Veri Seti

| | |
| --- | --- |
| **Kaynak** | [TidyTuesday 2020-01-21](https://github.com/rfordatascience/tidytuesday/tree/main/data/2020/2020-01-21), [spotifyr](https://www.rcharlie.com/spotifyr/) paketiyle Spotify Web API'den toplanmış |
| **Boyut** | 32.833 satır (şarkı × çalma listesi) → **28.352 benzersiz şarkı**, 10.692 sanatçı, 471 çalma listesi |
| **Türler** | Pop, Rap, Rock, Latin, R&B, EDM (6 tür, 24 alt tür) |
| **Yıllar** | 1957 – 2020 (şarkıların %58'i 2015 sonrası) |

| Özellik | Açıklama |
| --- | --- |
| `danceability` | Tempo, ritim düzenliliği ve vuruş gücüne göre dans edilebilirlik (0-1) |
| `energy` | Yoğunluk ve aktivite hissi (0-1) |
| `valence` | Müzikal pozitiflik: yüksek = mutlu/neşeli, düşük = hüzünlü/öfkeli (0-1) |
| `acousticness` | Akustik olma olasılığı (0-1) |
| `speechiness` | Konuşma/söz oranı (rap ve podcast'te yüksek) (0-1) |
| `instrumentalness` | Vokalsiz olma olasılığı (0-1) |
| `liveness` | Canlı kayıt olma olasılığı (0-1) |
| `loudness`, `tempo` | Ortalama ses yüksekliği (dB), tempo (BPM) |
| `track_popularity` | Spotify popülerlik skoru (0-100) |

---

## 🔍 Öne Çıkan Bulgular

| Metrik | Değer |
| --- | --- |
| Medyan şarkı süresi | 3,62 dk |
| Ses yüksekliği artışı (1960'lar → 2010'lar) | **+3,5 dB** |
| Tür tahmini doğruluğu | **%58,4** (rastgele tahmin: %18,7) |
| En popüler / en az popüler tür | Pop (ort. 48,9) / EDM (ort. 35,4) |
| Ses kümesi | 5 |

1. **🔊 Loudness war gerçek.** Ortalama ses yüksekliği 1960'larda −9,9 dB iken 2010'larda −6,4 dB. Artış 1990'larda dijital mastering ile başlıyor.
2. **⏱️ Şarkılar kısalıyor.** 1980'lerde ortalama 4,47 dk, 2020'de 3,24 dk. Streaming'de her dinlenme sayıldığı için kısa şarkılar avantajlı.
3. **😔 Müzik hüzünleniyor.** Pozitiflik 2000'lerde 0,60 iken 2010'larda 0,47'ye düştü.
4. **🎛️ Her türün bir ses imzası var.** EDM en enerjik ve enstrümantal; rap konuşma oranında ortalamanın 0,9 std üstünde; rock en az dans edilebilir; latin en mutlu; R&B en sakin ve akustik tür.
5. **😠 EDM'nin üçte ikisi "gergin".** EDM şarkılarının %65'i yüksek enerjili ama düşük pozitif; Latin şarkıların %64'ü "mutlu & enerjik".
6. **⭐ Ses popülerliği açıklamıyor.** Popüler (üst %25) ve az dinlenen (alt %25) şarkılar arasındaki en büyük fark bile **küçük** (enstrümantallik, Cohen's d = −0,40). p-değerleri ~0 ama bu büyük örneklemden kaynaklanıyor: *istatistiksel olarak anlamlı ≠ pratikte önemli*.
7. **🤖 Ses türü ele veriyor, ama pop'u değil.** Model rock'ı %76, EDM'i %73, rap'i %71 doğrulukla tanıyor; pop'u ise sadece %32. Pop, ses olarak her türden bir şey barındırıyor.
8. **🎸 Klasikler rock.** Veri setindeki 1970'ler şarkılarının %89'u rock; 2010'larda bu oran %7.

📄 Tüm tablolar: [`reports/analysis_report.md`](reports/analysis_report.md) · Adım adım analiz: [`notebooks/eda.ipynb`](notebooks/eda.ipynb)

---

## 🚀 Kurulum ve Kullanım

```bash
git clone https://github.com/FerhatAkyuz/spotify-music-analysis.git
cd spotify-music-analysis

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

| Komut | Ne yapar? |
| --- | --- |
| `python main.py analyze` | Tüm analiz: model, kümeleme, 18 grafik, interaktif dashboard, rapor (~20 sn) |
| `python main.py recommend "Blinding Lights"` | Benzer şarkıları önerir |
| `python main.py recommend "bad guy" --artist "Billie Eilish" -n 15 --same-genre` | Aynı türden 15 öneri |
| `python main.py mood --energy 0.3 --valence 0.2 --acousticness 0.8` | Ruh haline göre öneri |
| `python main.py compare "Blinding Lights" "Someone You Loved"` | İki şarkının ses özelliklerini karşılaştırır |
| `pytest -v` | 41 test |

```
$ python main.py analyze

📥 [1/6] Veri yükleniyor ve doğrulanıyor...
   32,833 satır → 28,352 benzersiz şarkı
🧹 [2/6] Temizlenmiş veri kaydediliyor...
🤖 [3/6] Tür tahmin modeli eğitiliyor...
   Doğruluk %58.4 (taban %18.7)
🗺️  [4/6] Ses kümeleri bulunuyor...
   5 küme: Neşeli · Dans, Enstrümantal · Karanlık, Yüksek enerjili · Karanlık, Akustik · Sakin, Sözlü / Rap
📊 [5/6] Grafikler ve interaktif dashboard oluşturuluyor...
   18 grafik + reports/interactive_dashboard.html + docs/index.html
📝 [6/6] Rapor yazılıyor...
```

---

## 🔎 Öneri Motoru

İçerik tabanlı bir öneri sistemi: dinleme geçmişi değil, şarkının **nasıl duyulduğu** kullanılır.

1. 10 ses özelliği standartlaştırılır (z-skoru), böylece dB, BPM ve 0-1 ölçekleri karşılaştırılabilir olur.
2. Türü en çok belirleyen özellikler (dans, enerji, pozitiflik) daha ağır, süre ve canlılık daha hafif ağırlıklandırılır.
3. Her şarkı bir vektör olur; benzerlik **kosinüs benzerliği** ile ölçülür.
4. Aynı şarkının remix / farklı sürümleri sonuçlardan çıkarılır (`"Despacito - Remix"` → `despacito`).

```
$ python main.py recommend "Blinding Lights" -n 5

🎵 Blinding Lights – The Weeknd (Pop, 2019)

   benzerlik                           track_name          track_artist playlist_genre  track_popularity
1      0.987                      Part-Time Lover                 Dabin            edm                53
2      0.982  It's All on U - T-Mass & LZRD Remix              ILLENIUM            rap                61
3      0.982                            POP/STARS                  K/DA            pop                75
4      0.980                           Painkiller              DREAMERS            pop                56
5      0.976                        Got You There  Matrix & Futurebound            edm                52
```

```
$ python main.py mood --energy 0.3 --valence 0.2 --acousticness 0.8 -n 4

🎯 Hedef: Enerji = 0.3, Pozitiflik (valence) = 0.2, Akustiklik = 0.8

   benzerlik                                     track_name   track_artist playlist_genre  track_popularity
1      0.975                                          Years       Astrid S            pop                69
2      0.969  Lost - Recorded at Metropolis Studios, London    Jorja Smith            r&b                54
3      0.964                      La soledad - Versión 2001  Laura Pausini          latin                60
4      0.963                                        Falling   Harry Styles            r&b                88
```

Öneriler tür sınırlarını aşabiliyor: "Blinding Lights"a en yakın şarkılar EDM ve synth-pop. Bu bir hata değil, şarkının 80'ler synth-wave sesine sahip olmasının sonucu.

---

## 🤖 Tür Tahmini

**Soru:** Sadece ses özelliklerine bakarak şarkının türünü tahmin edebilir miyiz?

- Random Forest (200 ağaç), sadece tek bir türde yer alan şarkılar (etiket belirsizliğini önlemek için)
- %80 eğitim / %20 test, sınıf oranları korunarak (stratified)
- Özellik önemi: **permütasyon önemi** (bir özellik karıştırılınca doğruluk ne kadar düşüyor?)

| | Pop | Rap | Rock | Latin | R&B | EDM |
| --- | --- | --- | --- | --- | --- | --- |
| Duyarlılık (recall) | %32 | %71 | **%76** | %41 | %52 | %73 |

Türü en çok ele veren özellikler: **dans edilebilirlik**, **konuşma oranı** ve **tempo**.

| Karışıklık matrisi | Özellik önemi |
| --- | --- |
| ![](reports/figures/14_tur_tahmini_karisiklik.png) | ![](reports/figures/15_ozellik_onemi.png) |

---

## 🗺️ Müzik Haritası

Türler insanların koyduğu etiketler. Peki sadece sese bakınca şarkılar nasıl gruplanır?

- 8 ses özelliği standartlaştırıldı, **K-Means** ile kümelendi
- Küme sayısı (k = 3…8) **silhouette skoru** ile seçildi → k = 5
- Görselleştirme için **PCA** ile 2 boyuta indirildi (PC1: enerji ↔ akustiklik, PC2: dans ve pozitiflik)

| Küme | Şarkı | Baskın tür |
| --- | --- | --- |
| Neşeli · Dans | 9.661 | Karışık (Latin %24, Pop %21) |
| Yüksek enerjili · Karanlık | 8.046 | EDM %27, Rock %27 |
| Akustik · Sakin | 4.242 | R&B %32 |
| Sözlü / Rap | 4.029 | Rap %57 |
| Enstrümantal · Karanlık | 2.373 | EDM %57 |

![Müzik haritası](reports/figures/16_muzik_haritasi.png)

---

## 📁 Proje Yapısı

```
spotify-music-analysis/
│
├── data/
│   ├── raw/spotify_songs.csv             # Ham veri (32.833 satır)
│   └── processed/tracks_clean.csv        # Şarkı düzeyinde tekilleştirilmiş veri
│
├── docs/index.html                       # İnteraktif dashboard (GitHub Pages)
├── notebooks/eda.ipynb                   # Adım adım analiz
│
├── reports/
│   ├── analysis_report.md                # Otomatik rapor
│   ├── interactive_dashboard.html        # İnteraktif dashboard
│   ├── figures/                          # 18 grafik + önizleme
│   └── tables/                           # 24 CSV tablo
│
├── src/
│   ├── config.py                         # Yollar, özellik adları, renkler
│   ├── data_loader.py                    # Okuma ve değer aralığı doğrulaması
│   ├── cleaning.py                       # Tarih ayrıştırma, ruh hali, tekilleştirme
│   ├── analysis.py                       # Tür, popülerlik, zaman ve yapı analizleri
│   ├── model.py                          # Tür tahmini (Random Forest)
│   ├── clustering.py                     # K-Means + PCA müzik haritası
│   ├── recommender.py                    # Kosinüs benzerliğiyle öneri motoru
│   ├── visualization.py                  # Statik grafikler + dashboard
│   ├── interactive.py                    # Plotly interaktif dashboard
│   └── report.py                         # Markdown rapor + CSV tablolar
│
├── tests/                                # 41 test
├── .github/workflows/tests.yml           # GitHub Actions CI
└── main.py                               # CLI: analyze, recommend, mood, compare
```

---

## 📈 Grafikler

| Türlerin ses profili | Ortalamadan sapmalar |
| --- | --- |
| ![](reports/figures/01_tur_radar.png) | ![](reports/figures/02_tur_sapmalari.png) |

| Ruh hali haritası | Popüler şarkıları ne ayırıyor? |
| --- | --- |
| ![](reports/figures/05_ruh_hali_haritasi.png) | ![](reports/figures/07_populer_vs_az_dinlenen.png) |

| Yıllara göre trendler | On yıllara göre türler |
| --- | --- |
| ![](reports/figures/09_yillara_gore_trendler.png) | ![](reports/figures/10_on_yillara_gore_turler.png) |

| Tempo | En popüler sanatçılar |
| --- | --- |
| ![](reports/figures/12_tempo.png) | ![](reports/figures/08_populer_sanatcilar.png) |

| Özellik dağılımları | Korelasyon |
| --- | --- |
| ![](reports/figures/03_ozellik_dagilimlari.png) | ![](reports/figures/13_korelasyon.png) |

---

## 🧪 Testler

```bash
pytest -v
```

| Dosya | Kapsam |
| --- | --- |
| `test_data.py` | Değer aralığı doğrulaması, farklı tarih biçimleri, ruh hali bölgeleri, tekilleştirme ve tür sayımı, popülerlik grupları |
| `test_analysis.py` | Türleri net ayrışan **sentetik veriyle** model, öneri motoru ve kümelemenin doğru çalıştığının kanıtı (ör. kümeleme 3 sentetik grubu bulmalı) + gerçek veride tutarlılık kontrolleri |
| `test_imports.py` | Tüm modüllerin her Python sürümünde içe aktarılabildiği ve CLI'ın kurulabildiği |

Testler geliştirme sırasında iki gerçek hata yakaladı:
- Popülerliği 0 olan şarkıların dışlanmasında `~True` ifadesi Python'da `-2` döndürdüğü için filtre hiç çalışmıyordu.
- Python 3.12'de geçerli olan iç içe tırnaklı bir f-string, CI'da Python 3.10 ve 3.11'de `SyntaxError` verdi.

Her push'ta GitHub Actions testleri Python 3.10, 3.11 ve 3.12 üzerinde çalıştırır.

---

## ⚠️ Sınırlılıklar

- Veri, 2020'deki Spotify çalma listelerinden toplandı. Eski şarkılar o dönemin tamamını değil, **bugün hâlâ dinlenen klasikleri** temsil eder ("1970'lerin %89'u rock" bulgusu bu yüzden).
- Popülerlik skoru verinin toplandığı andaki anlık bir değerdir.
- Tür etiketi şarkının değil çalma listesinin türüdür; aynı şarkı birden fazla türde olabilir (1.686 şarkı).
- Ses özellikleri Spotify'ın kendi algoritmalarıyla hesaplanmıştır; nasıl hesaplandıkları tam olarak açık değildir.

---

## 👤 Yazar

**Ferhat Akyüz** — Junior Data Analyst

[GitHub](https://github.com/FerhatAkyuz) · [E-posta](mailto:ferhatakyuz151@icloud.com)

## 📄 Lisans

Kod [MIT Lisansı](LICENSE) ile lisanslanmıştır. Veri seti TidyTuesday projesinden alınmıştır.
