# ⚡ ReflexLab – Refleks ve Hafıza Testi

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Platform](https://img.shields.io/badge/Platform-Windows-0078D6)
![Arayüz](https://img.shields.io/badge/Aray%C3%BCz-Tkinter-2fd18a)

ReflexLab, tepki süresini ve kısa süreli hafızayı ölçen bir Windows masaüstü uygulamasıdır. Python programlamaya giriş dersi projesi olarak geliştirilmiştir.

## İçindekiler

- [Özellikler](#özellikler)
- [Kurulum](#kurulum)
- [Kullanım](#kullanım)
- [EXE oluşturma](#exe-oluşturma)
- [Proje yapısı](#proje-yapısı)
- [Testler](#testler)
- [Veri saklama](#veri-saklama)
- [Yapay zeka kullanımı](#yapay-zeka-kullanımı)

## Özellikler

| Bölüm | Açıklama |
|---|---|
| Refleks Testi | 5 tur, erken tıklama algılama, ortalama ve en iyi süre |
| Renk Hafızası | 4 renk, her seviyede bir adım uzayan dizi |
| Sayı Hafızası | 3 basamaktan başlar, her doğru cevapta uzar |
| İstatistikler | Özet kartları, eğim çizgili Matplotlib grafikleri, geçmiş tablosu |
| Ses | Açılışta başlayan yarışma tarzı fon müziği ve efektler, sağ üstten açılıp kapatılır |

## Kurulum

Gereksinim: [Python 3.10 veya üzeri](https://www.python.org/downloads/windows/). Tkinter, python.org kurulumuyla birlikte gelir.

Depoyu indirip proje klasöründe bir terminal açın:

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python main.py
```

## Kullanım

- **Refleks:** Alana tıklayın veya boşluk tuşuna basın. Renk yeşile dönünce olabildiğince hızlı tekrar basın.
- **Renk:** "Oyunu Başlat" butonuna basın, diziyi izleyin ve aynı sırayla tıklayın.
- **Sayı:** Sayıyı ezberleyin, kaybolunca yazıp Enter'a basın.

Oyun sırasında başka bölüme geçilirse o oyun iptal edilir ve kaydedilmez.

> Ölçülen süreler fare, klavye ve ekran gecikmesini de içerir; tıbbi veya bilimsel ölçüm yerine geçmez.

## EXE oluşturma

`exe_olustur.bat` dosyasına çift tıklayın. İşlem bitince `dist\ReflexLab.exe` oluşur ve Python kurulu olmayan Windows bilgisayarlarda da çalıştırılabilir. İlk çalıştırmada internet bağlantısı gerekir.

## Proje yapısı

```text
ReflexLab/
├── main.py              # Pencere ve menü
├── refleks.py           # Refleks testi
├── renk_hafizasi.py     # Renk hafızası
├── sayi_hafizasi.py     # Sayı hafızası
├── istatistik.py        # İstatistik sayfası
├── oyun_mantigi.py      # Random ve NumPy hesaplamaları
├── veri.py              # Pandas ile CSV kayıt
├── grafikler.py         # Matplotlib grafikleri
├── ses.py               # Fon müziği ve ses efektleri
├── bilesenler.py        # Ortak arayüz bileşenleri
├── tema.py              # Renkler ve yazı tipi
├── tests/               # Birim testleri
├── requirements.txt
└── exe_olustur.bat
```

Kullanılan kütüphaneler: Tkinter, NumPy, Pandas, Matplotlib, Random, Time.

## Testler

```powershell
.venv\Scripts\python -m unittest discover -s tests -t .
```

## Veri saklama

Sonuçlar `%APPDATA%\ReflexLab\kayitlar.csv` dosyasında tutulur. Hiçbir veri internete gönderilmez.

## Yapay zeka kullanımı

Projenin geliştirme sürecinde Anthropic'in Claude adlı yapay zeka asistanından yardım alınmıştır. Uygulamanın ilk kodlarının oluşturulması, oyun mekaniklerinin geliştirilmesi, arayüz düzenlemeleri, hata ayıklama ve testlerin hazırlanması gibi aşamalarda kullanılmıştır.

Ana uygulama Python ve Tkinter kullanılarak Windows masaüstü için geliştirilmiştir. EXE oluşturma dosyasının ve proje dokümantasyonunun hazırlanmasında da Claude'dan yararlanılmıştır.

Kodlar geliştirme sürecinde incelenmiş ve ihtiyaçlara göre düzenlenmiştir. Birim testleri ve uygulamanın oyun akışları Windows ortamında tarafımdan test edilmiştir.
