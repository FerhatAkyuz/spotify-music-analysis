# 🎧 Spotify Şarkı Analizi – Rapor

> Bu rapor `python main.py analyze` komutuyla otomatik üretilmiştir.

## 1. Veri ve Temizleme

| Adım | Sonuç |
| --- | --- |
| Ham satır (şarkı × çalma listesi) | 32,833 |
| Benzersiz şarkı | 28,356 |
| Birden fazla listede tekrar eden satır | 4,477 |
| Adı/sanatçısı eksik (çıkarıldı) | 5 |
| Popülerliği 0 (popülerlik analizlerinde hariç) | 2,703 |
| Tempo = 0 (ölçüm hatası, boş bırakıldı) | 1 |
| Sadece yıl bilgisi olan yayın tarihi | 1,855 |

Bir şarkı birden fazla çalma listesinde (ve türde) bulunabildiği için analizler şarkı düzeyinde tekilleştirilmiş tabloyla yapıldı. Şarkının türü olarak ilk göründüğü listenin türü alındı; 1,686 şarkı birden fazla türde yer alıyor.

## 2. Genel Bakış

| Metrik | Değer |
| --- | --- |
| Şarkı / sanatçı / albüm | 28,352 / 10,692 / 22,543 |
| Çalma listesi | 471 |
| Tür / alt tür | 6 / 24 |
| Yayın yılı aralığı | 1957 – 2020 |
| Son 5 yılda (2015+) çıkan şarkı oranı | %58.2 |
| Medyan süre / tempo | 3.62 dk / 122.0 BPM |
| Majör tonda şarkı oranı | %56.6 |

## 3. Türler

| tur | sarki | danceability | energy | speechiness | acousticness | instrumentalness | liveness | valence | loudness | tempo | duration_min | track_popularity |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pop | 5132 | 0.638 | 0.701 | 0.074 | 0.172 | 0.063 | 0.177 | 0.502 | -6.377 | 120.963 | 3.635 | 45.905 |
| rap | 5398 | 0.716 | 0.65 | 0.197 | 0.197 | 0.08 | 0.191 | 0.505 | -7.09 | 120.585 | 3.557 | 41.846 |
| rock | 4305 | 0.519 | 0.733 | 0.058 | 0.147 | 0.066 | 0.205 | 0.533 | -7.56 | 125.069 | 4.136 | 39.694 |
| latin | 4136 | 0.711 | 0.71 | 0.1 | 0.213 | 0.053 | 0.182 | 0.607 | -6.483 | 118.528 | 3.621 | 41.45 |
| r&b | 4504 | 0.667 | 0.589 | 0.116 | 0.264 | 0.029 | 0.176 | 0.538 | -8.033 | 113.917 | 4.008 | 35.929 |
| edm | 4877 | 0.658 | 0.81 | 0.088 | 0.077 | 0.245 | 0.214 | 0.397 | -5.487 | 126.328 | 3.767 | 30.678 |

### Ortalamadan sapma (standart sapma cinsinden)

| playlist_genre | danceability | energy | speechiness | acousticness | instrumentalness | liveness | valence | loudness | tempo | duration_min |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pop | -0.11 | 0.01 | -0.33 | -0.02 | -0.12 | -0.09 | -0.04 | 0.15 | 0 | -0.14 |
| rap | 0.43 | -0.26 | 0.87 | 0.09 | -0.05 | 0 | -0.02 | -0.09 | -0.01 | -0.22 |
| rock | -0.92 | 0.19 | -0.49 | -0.13 | -0.11 | 0.09 | 0.09 | -0.24 | 0.15 | 0.35 |
| latin | 0.4 | 0.07 | -0.07 | 0.16 | -0.17 | -0.06 | 0.41 | 0.11 | -0.09 | -0.15 |
| r&b | 0.1 | -0.6 | 0.07 | 0.39 | -0.27 | -0.09 | 0.12 | -0.4 | -0.26 | 0.23 |
| edm | 0.03 | 0.61 | -0.2 | -0.45 | 0.66 | 0.15 | -0.48 | 0.44 | 0.2 | -0.01 |

- **EDM:** en enerjik, en yüksek sesli, en enstrümantal ve en az pozitif tür.
- **Rap:** konuşma oranı belirgin şekilde yüksek, en dans edilebilir türlerden.
- **Rock:** en az dans edilebilir, en uzun şarkılar.
- **Latin:** en pozitif (mutlu) tür.
- **R&B:** en sakin ve en akustik tür.

### En popüler alt türler

| playlist_genre | playlist_subgenre | sarki | populerlik | enerji | dans | pozitiflik | tempo |
| --- | --- | --- | --- | --- | --- | --- | --- |
| pop | post-teen pop | 1036 | 54.99 | 0.72 | 0.63 | 0.56 | 124.35 |
| rap | hip hop | 1296 | 53.29 | 0.56 | 0.72 | 0.51 | 118.07 |
| pop | dance pop | 1298 | 52.08 | 0.74 | 0.66 | 0.51 | 120.11 |
| rock | permanent wave | 964 | 51.81 | 0.71 | 0.53 | 0.54 | 124.74 |
| rap | trap | 1206 | 48.72 | 0.66 | 0.71 | 0.44 | 129.8 |
| latin | latin pop | 1097 | 47.2 | 0.69 | 0.68 | 0.61 | 120.16 |
| r&b | urban contemporary | 1187 | 46.33 | 0.57 | 0.64 | 0.47 | 117.78 |
| latin | reggaeton | 687 | 46.1 | 0.75 | 0.76 | 0.69 | 117.68 |
| r&b | hip pop | 803 | 44.6 | 0.62 | 0.67 | 0.53 | 116.32 |
| latin | tropical | 1158 | 41.87 | 0.67 | 0.7 | 0.54 | 116.94 |

### Ruh hali (pozitiflik × enerji)

| tur | Mutlu & Enerjik | Gergin & Öfkeli | Sakin & Huzurlu | Hüzünlü & Durgun |
| --- | --- | --- | --- | --- |
| pop | 46.2 | 39.9 | 3.6 | 10.3 |
| rap | 45.8 | 36.1 | 6.9 | 11.3 |
| rock | 49.8 | 35.6 | 4.7 | 9.8 |
| latin | 64.1 | 25.8 | 4.2 | 5.9 |
| r&b | 45.8 | 22.7 | 11.4 | 20.1 |
| edm | 31.2 | 65.4 | 1 | 2.4 |
| genel | 46.6 | 38.1 | 5.3 | 10 |

## 4. Popülerlik

| tur | sarki | ortalama | q1 | medyan | q3 | populer_orani_yuzde |
| --- | --- | --- | --- | --- | --- | --- |
| pop | 4,819 | 48.9 | 34 | 52 | 66 | 19.5 |
| rap | 4,965 | 45.5 | 34 | 48 | 60 | 9.6 |
| latin | 3,789 | 45.2 | 34 | 48 | 61 | 11.3 |
| rock | 3,920 | 43.6 | 29 | 47.5 | 61 | 9.9 |
| r&b | 4,016 | 40.3 | 25 | 42 | 57 | 7.8 |
| edm | 4,227 | 35.4 | 23 | 36 | 48 | 2.1 |

### Popüler (üst %25) ve az dinlenen (alt %25) şarkılar

| ozellik | ozellik_tr | populer_ort | az_dinlenen_ort | fark_yuzde | cohens_d | p_degeri | etki |
| --- | --- | --- | --- | --- | --- | --- | --- |
| instrumentalness | Enstrümantallik | 0.034 | 0.118 | -70.991 | -0.404 | 0 | Küçük |
| duration_min | Süre (dk) | 3.672 | 3.913 | -6.145 | -0.243 | 0 | Küçük |
| energy | Enerji | 0.679 | 0.713 | -4.775 | -0.192 | 0 | İhmal edilebilir |
| acousticness | Akustiklik | 0.196 | 0.157 | 25.078 | 0.181 | 0 | İhmal edilebilir |
| loudness | Ses yüksekliği (dB) | -6.469 | -6.943 | -6.833 | 0.164 | 0 | İhmal edilebilir |
| valence | Pozitiflik (valence) | 0.528 | 0.501 | 5.372 | 0.115 | 0 | İhmal edilebilir |
| liveness | Canlı kayıt | 0.18 | 0.196 | -8.053 | -0.104 | 0.007 | İhmal edilebilir |
| danceability | Dans edilebilirlik | 0.662 | 0.648 | 2.155 | 0.096 | 0 | İhmal edilebilir |
| tempo | Tempo (BPM) | 121.435 | 120.637 | 0.662 | 0.029 | 0.892 | İhmal edilebilir |
| speechiness | Konuşma oranı | 0.107 | 0.105 | 1.051 | 0.011 | 0.589 | İhmal edilebilir |

Hiçbir ses özelliğinin popülerlikle **orta veya büyük** düzeyde ilişkisi yok: en büyük etki bile küçük (|d| = 0.40, en güçlü korelasyon |r| = 0.13). Popüler şarkılar biraz daha kısa ve daha az enstrümantal; ama popülerliği asıl belirleyen şeyler (sanatçının tanınırlığı, pazarlama, çalma listesi yerleşimi) bu veride yok.

### En popüler sanatçılar (en az 10 şarkı)

| sanatci | sarki | ort_populerlik | ana_tur |
| --- | --- | --- | --- |
| Billie Eilish | 26 | 77 | r&b |
| Tones and I | 10 | 74.6 | pop |
| Green Day | 10 | 73.2 | pop |
| Camila Cabello | 16 | 72.2 | pop |
| Khalid | 28 | 71.6 | pop |
| AC/DC | 14 | 71.4 | rock |
| Ava Max | 11 | 71.2 | pop |
| One Direction | 12 | 71 | pop |
| 5 Seconds of Summer | 12 | 70.2 | pop |
| Rex Orange County | 10 | 69.9 | pop |

## 5. Müzik Zamanla Nasıl Değişti?

| on_yil | sarki | duration_min | loudness | energy | acousticness | danceability | valence | speechiness | tempo |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1960'ler | 132 | 3.626 | -9.922 | 0.591 | 0.342 | 0.514 | 0.616 | 0.054 | 122.907 |
| 1970'ler | 783 | 4.285 | -9.685 | 0.638 | 0.244 | 0.54 | 0.609 | 0.055 | 123.219 |
| 1980'ler | 1090 | 4.466 | -9.493 | 0.695 | 0.156 | 0.61 | 0.628 | 0.058 | 121.524 |
| 1990'ler | 2081 | 4.418 | -8.55 | 0.665 | 0.143 | 0.668 | 0.599 | 0.119 | 115.807 |
| 2000'ler | 3807 | 4.126 | -6.643 | 0.714 | 0.164 | 0.646 | 0.6 | 0.113 | 119.308 |
| 2010'ler | 19830 | 3.602 | -6.386 | 0.703 | 0.18 | 0.661 | 0.474 | 0.111 | 121.649 |
| 2020'ler | 626 | 3.241 | -6.89 | 0.672 | 0.211 | 0.668 | 0.471 | 0.115 | 121.98 |

- **Loudness war:** Ortalama ses yüksekliği 1960'ler'den 2010'ler'e -9.9 dB → -6.4 dB (+3.5 dB).
- **Şarkılar kısalıyor:** 1980'lerde ortalama 4.47 dk, 2020'lerde 3.24 dk.
- **Müzik hüzünleniyor:** Pozitiflik 2000'lerde 0.60 iken 2010'larda 0.47.

Not: Veri seti 2020'deki çalma listelerinden toplandığı için eski şarkılar o dönemin tamamını değil, bugün hâlâ dinlenen "klasikleri" temsil eder.

## 6. Müzikal Yapı

| ton | Majör | Minör | toplam | pay_yuzde |
| --- | --- | --- | --- | --- |
| C | 2207 | 794 | 3001 | 10.6 |
| C♯/D♭ | 2274 | 1162 | 3436 | 12.1 |
| D | 1920 | 558 | 2478 | 8.7 |
| D♯/E♭ | 350 | 447 | 797 | 2.8 |
| E | 720 | 1205 | 1925 | 6.8 |
| F | 986 | 1315 | 2301 | 8.1 |
| F♯/G♭ | 1019 | 1242 | 2261 | 8 |
| G | 2127 | 780 | 2907 | 10.3 |
| G♯/A♭ | 1360 | 706 | 2066 | 7.3 |
| A | 1405 | 1226 | 2631 | 9.3 |
| A♯/B♭ | 703 | 1269 | 1972 | 7 |
| B | 963 | 1614 | 2577 | 9.1 |

| tur | Majör | Minör |
| --- | --- | --- |
| pop | 59.2 | 40.8 |
| rap | 52.3 | 47.7 |
| rock | 69.3 | 30.7 |
| latin | 56.2 | 43.8 |
| r&b | 52.2 | 47.8 |
| edm | 51.7 | 48.3 |

| tur | ortalama | q1 | medyan | q3 |
| --- | --- | --- | --- | --- |
| pop | 121 | 103 | 120 | 131 |
| rap | 120.6 | 92.4 | 120 | 145 |
| rock | 125.1 | 104 | 124 | 142.2 |
| latin | 118.5 | 96 | 112 | 128 |
| r&b | 113.9 | 92.4 | 108.1 | 129.8 |
| edm | 126.3 | 124 | 127.9 | 128 |

## 7. Ses Özelliklerinden Tür Tahmini

Random Forest (200 ağaç), sadece tek bir türde yer alan şarkılar, %80 eğitim / %20 test (21,332 / 5,333).

| Model | Doğruluk |
| --- | --- |
| Taban (en sık sınıf) | %18.7 |
| Random Forest | **%58.4** (makro F1 0.567) |

| # | kesinlik | duyarlilik | f1 | ornek |
| --- | --- | --- | --- | --- |
| pop | 0.421 | 0.32 | 0.363 | 820 |
| rap | 0.594 | 0.707 | 0.646 | 999 |
| rock | 0.654 | 0.757 | 0.702 | 853 |
| latin | 0.535 | 0.408 | 0.463 | 796 |
| r&b | 0.507 | 0.516 | 0.511 | 890 |
| edm | 0.699 | 0.732 | 0.715 | 975 |

### Karışıklık matrisi (satır yüzdesi)

| gercek | pop | rap | rock | latin | r&b | edm |
| --- | --- | --- | --- | --- | --- | --- |
| pop | 32 | 9.5 | 17.4 | 10.1 | 14.5 | 16.5 |
| rap | 4.4 | 70.7 | 2.1 | 5.8 | 11.4 | 5.6 |
| rock | 6.6 | 2.5 | 75.7 | 2 | 9.3 | 4 |
| latin | 12.9 | 17.6 | 6.9 | 40.8 | 13.9 | 7.8 |
| r&b | 6.2 | 21.9 | 9.7 | 8.4 | 51.6 | 2.2 |
| edm | 10.5 | 4.9 | 3.8 | 5.1 | 2.5 | 73.2 |

Rock, EDM ve Rap sesleriyle kolay ayırt ediliyor. **Pop** ise en zor tür: pop şarkıların sadece üçte biri doğru tahmin ediliyor, çünkü pop ses olarak her türden bir şey barındırıyor. Latin ve R&B sıkça Rap ile karışıyor (reggaeton ve urban contemporary alt türleri).

| ozellik | ozellik_tr | onem | std |
| --- | --- | --- | --- |
| danceability | Dans edilebilirlik | 0.121 | 0.007 |
| speechiness | Konuşma oranı | 0.089 | 0.007 |
| tempo | Tempo (BPM) | 0.088 | 0.007 |
| energy | Enerji | 0.062 | 0.004 |
| valence | Pozitiflik (valence) | 0.045 | 0.004 |
| instrumentalness | Enstrümantallik | 0.043 | 0.003 |
| duration_min | Süre (dk) | 0.04 | 0.006 |
| loudness | Ses yüksekliği (dB) | 0.037 | 0.004 |
| acousticness | Akustiklik | 0.026 | 0.005 |
| liveness | Canlı kayıt | 0.005 | 0.003 |
| mode | Majör/Minör | 0.004 | 0.001 |
| key | Ton | -0.003 | 0.002 |

## 8. Müzik Haritası: Ses Kümeleri

K-Means, k = 5 (silhouette skoruna göre seçildi). PCA ilk iki bileşeni varyansın %45'ini açıklıyor.

| k | silhouette |
| --- | --- |
| 3 | 0.154 |
| 4 | 0.169 |
| 5 | 0.175 |
| 6 | 0.162 |
| 7 | 0.163 |
| 8 | 0.167 |

| kume | sarki | danceability | energy | speechiness | acousticness | instrumentalness | valence | loudness | tempo | track_popularity |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1. Neşeli · Dans | 9661 | 0.737 | 0.728 | 0.075 | 0.141 | 0.016 | 0.684 | -6.344 | 113.765 | 41.033 |
| 2. Enstrümantal · Karanlık | 2373 | 0.662 | 0.782 | 0.072 | 0.075 | 0.748 | 0.389 | -7.028 | 125.07 | 29.624 |
| 3. Yüksek enerjili · Karanlık | 8046 | 0.544 | 0.797 | 0.074 | 0.065 | 0.024 | 0.381 | -5.317 | 132.564 | 38.486 |
| 4. Akustik · Sakin | 4242 | 0.601 | 0.425 | 0.073 | 0.523 | 0.097 | 0.395 | -10.579 | 112.566 | 41.624 |
| 5. Sözlü / Rap | 4029 | 0.723 | 0.669 | 0.314 | 0.183 | 0.011 | 0.547 | -6.862 | 121.475 | 40.281 |

| kume | pop | rap | rock | latin | r&b | edm |
| --- | --- | --- | --- | --- | --- | --- |
| 1. Neşeli · Dans | 20.9 | 14.9 | 11.4 | 24.4 | 18.3 | 10.1 |
| 2. Enstrümantal · Karanlık | 12.1 | 10.3 | 9.3 | 8.1 | 3.4 | 56.8 |
| 3. Yüksek enerjili · Karanlık | 22.3 | 9.7 | 26.5 | 7.9 | 6.9 | 26.7 |
| 4. Akustik · Sakin | 18.3 | 15.7 | 19.1 | 11.2 | 31.9 | 3.8 |
| 5. Sözlü / Rap | 6.3 | 56.5 | 1 | 11.6 | 18.4 | 6.2 |

## 9. Şarkı Öneri Motoru

Standartlaştırılmış ve ağırlıklandırılmış ses özellikleri üzerinden kosinüs benzerliği. Aynı şarkının remix / farklı sürümleri sonuçlardan çıkarılır.

**Blinding Lights – The Weeknd** için öneriler:

| # | track_name | track_artist | playlist_genre | benzerlik |
| --- | --- | --- | --- | --- |
| 1 | Part-Time Lover | Dabin | edm | 0.987 |
| 2 | It's All on U - T-Mass & LZRD Remix | ILLENIUM | rap | 0.982 |
| 3 | POP/STARS | K/DA | pop | 0.982 |
| 4 | Painkiller | DREAMERS | pop | 0.98 |
| 5 | Got You There | Matrix & Futurebound | edm | 0.976 |

**bad guy – Billie Eilish** için öneriler:

| # | track_name | track_artist | playlist_genre | benzerlik |
| --- | --- | --- | --- | --- |
| 1 | Mata Montana | Mata | rap | 0.96 |
| 2 | Play for Keeps (feat. La Capone) | Rondonumbanine | rap | 0.943 |
| 3 | Quarteto Fodástico | Perera DJ | rap | 0.937 |
| 4 | Sound Bwoy Bureill | Smif-N-Wessun | rap | 0.936 |
| 5 | Nike Ticks | YNG Martyr | rap | 0.935 |

**Circles – Post Malone** için öneriler:

| # | track_name | track_artist | playlist_genre | benzerlik |
| --- | --- | --- | --- | --- |
| 1 | Si No Fue Asi | Midel | rap | 0.919 |
| 2 | Waking up Alive | LIZOT | edm | 0.912 |
| 3 | All I Wanna Do | Martin Jensen | pop | 0.91 |
| 4 | The Sign | R.I.O. | edm | 0.901 |
| 5 | FAST | Arizona Zervas | rap | 0.9 |
