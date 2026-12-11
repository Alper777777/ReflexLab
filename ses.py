"""Yarışma tarzı fon müziği ve ses efektleri.

Sesler NumPy ile üretilir, ayrıca ses dosyası veya kütüphane gerekmez.
Çalma işi Windows'un kendi MCI arayüzüyle yapılır; böylece müzik ve efekt
aynı anda duyulabilir. Windows dışında sessizce devre dışı kalır.
"""

import ctypes
import tempfile
import wave
from pathlib import Path

import numpy as np

HIZ = 22050  # örnekleme hızı (Hz)
KLASOR = Path(tempfile.gettempdir()) / "ReflexLab_ses"


def _zaman(sure):
    return np.arange(int(HIZ * sure)) / HIZ


def _nota(frekans, sure, siddet=0.4, sonum=6.0):
    """Hızlı başlayıp yumuşakça sönen tek nota."""
    t = _zaman(sure)
    zarf = np.minimum(1, t / 0.008) * np.exp(-sonum * t) * np.minimum(1, (sure - t) / 0.02)
    dalga = np.sin(2 * np.pi * frekans * t) + 0.25 * np.sin(4 * np.pi * frekans * t)
    return siddet * zarf * dalga


def _dogru():
    return np.concatenate([_nota(659, 0.09, sonum=8), _nota(988, 0.28, sonum=9)])


def _yanlis():
    """İki kademeli, pes 'bzzt' sesi."""
    parcalar = []
    for frekans, sure in ((196, 0.17), (139, 0.42)):
        t = _zaman(sure)
        dalga = sum(np.sin(2 * np.pi * frekans * n * t) / n for n in (1, 3, 5, 7))
        zarf = np.minimum(1, t / 0.01) * np.minimum(1, (sure - t) / 0.06)
        parcalar.append(0.32 * zarf * dalga)
    return np.concatenate([parcalar[0], np.zeros(int(HIZ * 0.04)), parcalar[1]])


def _bitis():
    """Oyun tamamlanınca kısa bir fanfar."""
    notalar = [_nota(f, 0.12, sonum=5) for f in (523, 659, 784)]
    return np.concatenate(notalar + [_nota(1047, 0.6, sonum=4)])


def _muzik():
    """10 saniyelik, kesintisiz dönen, kısık gerilim müziği (96 BPM, 16 vuruş)."""
    vurus = 60 / 96
    parca = np.zeros(int(HIZ * vurus * 16))

    def ekle(an, ses):
        bas = int(HIZ * an * vurus)
        son = min(bas + len(ses), len(parca))
        parca[bas:son] += ses[:son - bas]

    # La minör -> Fa majör, her akor 8 vuruş
    for olcu, (bas_nota, akor) in enumerate([(110.0, (220.0, 261.6, 329.6)),
                                             (87.3, (174.6, 220.0, 261.6))]):
        ilk = olcu * 8
        t = _zaman(8 * vurus)
        zarf = np.sin(np.pi * t / t[-1]) ** 0.6  # başta ve sonda sıfır: ek yeri duyulmaz
        ekle(ilk, 0.025 * zarf * sum(np.sin(2 * np.pi * f * t) for f in akor))
        for v in range(8):
            ekle(ilk + v, _nota(bas_nota * 2, 0.35, 0.11, sonum=9))   # nabız
            ekle(ilk + v + 0.5, _nota(1760, 0.05, 0.035, sonum=60))   # saat tıkırtısı
        for v, f in zip((3, 3.5, 7, 7.5), (akor[1], akor[2], akor[2], akor[1])):
            ekle(ilk + v, _nota(f * 2, 0.3, 0.05, sonum=8))
    return parca


def sesleri_uret():
    """Tüm sesleri ad -> [-1, 1] aralığında NumPy dizisi olarak döndürür."""
    sesler = {"dogru": _dogru(), "yanlis": _yanlis(), "bitis": _bitis(), "muzik": _muzik()}
    for i, frekans in enumerate((330, 392, 494, 587)):  # dört renk tuşu
        sesler[f"renk{i}"] = _nota(frekans, 0.3, 0.35, sonum=5)
    return sesler


def wav_yaz(yol, dizi):
    veri = (np.clip(dizi, -1, 1) * 32767).astype("<i2")
    with wave.open(str(yol), "wb") as dosya:
        dosya.setnchannels(1)
        dosya.setsampwidth(2)
        dosya.setframerate(HIZ)
        dosya.writeframes(veri.tobytes())


class SesYoneticisi:
    def __init__(self):
        self.acik = True
        self._muzik_isteniyor = False
        self._hazir = set()
        self._mci_islevi = None

    def hazirla(self):
        """Ses dosyalarını üretip açar. Hata olursa oyun sessiz çalışır."""
        windll = getattr(ctypes, "windll", None)
        if windll is None or self._hazir:
            return
        try:
            self._mci_islevi = windll.winmm.mciSendStringW
            KLASOR.mkdir(parents=True, exist_ok=True)
        except (AttributeError, OSError):
            return
        for ad, dizi in sesleri_uret().items():
            yol = KLASOR / f"{ad}.wav"
            try:
                wav_yaz(yol, dizi)
            except OSError:
                pass  # başka bir pencere kullanıyor olabilir; eski dosya yeterli
            if self._mci(f'open "{yol}" type mpegvideo alias rl_{ad}'):
                self._hazir.add(ad)

    def _mci(self, komut):
        return self._mci_islevi is not None and self._mci_islevi(komut, None, 0, None) == 0

    def cal(self, ad):
        if self.acik and ad in self._hazir:
            self._mci(f"play rl_{ad} from 0")

    def muzik_baslat(self):
        if self._muzik_isteniyor:
            return
        self._muzik_isteniyor = True
        if self.acik and "muzik" in self._hazir:
            self._mci("play rl_muzik from 0 repeat")

    def muzik_durdur(self):
        pass  # müzik uygulama boyunca çalsın

    def degistir(self):
        """Sesi açar/kapatır, yeni durumu döndürür."""
        self.acik = not self.acik
        if "muzik" in self._hazir:
            if not self.acik:
                self._mci("stop rl_muzik")
            elif self._muzik_isteniyor:
                self._mci("play rl_muzik from 0 repeat")
        return self.acik


ses = SesYoneticisi()
