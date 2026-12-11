"""Oyun kuralları ve hesaplamalar. Arayüzden bağımsızdır, tek başına test edilebilir."""

import random

import numpy as np

TUR_SAYISI = 5
BASLANGIC_BASAMAK = 3


def rastgele_bekleme():
    """Renk değişmeden önceki bekleme süresi (milisaniye)."""
    return random.randint(1500, 4000)


def ortalama(degerler):
    """Yuvarlanmış ortalama; liste boşsa None."""
    return int(round(float(np.mean(degerler)))) if len(degerler) else None


def en_iyi(sureler):
    """En kısa tepki süresi; liste boşsa None."""
    return int(np.min(sureler)) if len(sureler) else None


def egim(degerler):
    """Oyun başına ortalama değişim (doğrusal eğilim); 2'den az veri varsa None."""
    if len(degerler) < 2:
        return None
    return float(np.polyfit(np.arange(len(degerler)), degerler, 1)[0])


def dizi_uzat(dizi):
    """Renk dizisine 0-3 arası yeni bir renk ekler."""
    return dizi + [random.randint(0, 3)]


def sayi_uret(uzunluk):
    """İstenen uzunlukta rakam dizisi (baştaki sıfır korunsun diye metin)."""
    return "".join(str(random.randint(0, 9)) for _ in range(uzunluk))


def gosterme_suresi(uzunluk):
    """Sayının ekranda kalma süresi (milisaniye)."""
    return 1200 + uzunluk * 450
