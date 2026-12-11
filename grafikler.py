"""Matplotlib performans grafikleri."""

from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator

from oyun_mantigi import egim, en_iyi
from tema import KART, MAVI, METIN, MOR, TURUNCU, YESIL
from veri import sureleri_coz

SON_OYUN = 30  # grafikte gösterilecek en fazla oyun


def _bicimle(eksen, baslik, birim, veri_var):
    eksen.set_facecolor("#0b0f1f")
    eksen.set_title(baslik, color=METIN, fontsize=10)
    eksen.set_ylabel(birim, color=METIN, fontsize=8)
    eksen.tick_params(colors=METIN, labelsize=8)
    eksen.grid(alpha=0.15)
    eksen.xaxis.set_major_locator(MaxNLocator(integer=True))
    eksen.yaxis.set_major_locator(MaxNLocator(integer=True))
    eksen.set_ylim(bottom=0)
    if not veri_var:
        eksen.text(0.5, 0.5, "Henüz veri yok", transform=eksen.transAxes,
                   ha="center", va="center", color=METIN)


def _ciz(eksen, degerler, renk, etiket=None):
    """Noktasız çizgi ve kesikli eğim (eğilim) çizgisi."""
    if not degerler:
        return
    if len(degerler) == 1:  # tek oyunla eğim olmaz: düz bir çizgi göster
        eksen.plot([0.6, 1.4], degerler * 2, color=renk, linewidth=2, label=etiket)
        return
    x = range(1, len(degerler) + 1)
    eksen.plot(x, degerler, color=renk, linewidth=2, label=etiket)
    if etiket is None:  # iki çizgili grafikte dolgu renkleri karışır
        eksen.fill_between(x, degerler, color=renk, alpha=0.10, linewidth=0)
    m = egim(degerler)
    orta_x, orta_y = (len(degerler) + 1) / 2, sum(degerler) / len(degerler)
    eksen.plot([1, len(degerler)], [orta_y + m * (1 - orta_x), orta_y + m * (len(degerler) - orta_x)],
               color=renk, linewidth=1.3, linestyle="--", alpha=0.9)


def _egim_yazisi(degerler):
    m = egim(degerler)
    if m is None:
        return ""
    m = round(m, 1) + 0.0  # -0.0 yazılmasın
    return f"  •  eğim {m:+g}/oyun"


def grafik_olustur(defter):
    """Üç grafiği içeren Figure nesnesini döndürür."""
    sekil = Figure(figsize=(6.4, 4), dpi=100, facecolor=KART, layout="constrained")
    alan = sekil.add_gridspec(2, 2)

    refleks = defter.oyunlar("refleks").tail(SON_OYUN)
    ortalamalar = [int(s) for s in refleks["skor"]]
    en_iyiler = [en_iyi(sureleri_coz(m)) for m in refleks["sureler"]]
    eksen = sekil.add_subplot(alan[0, :])
    _ciz(eksen, ortalamalar, MAVI, "Ortalama")
    _ciz(eksen, en_iyiler, TURUNCU, "En iyi")
    _bicimle(eksen, "Refleks süresi (düşük daha iyi)" + _egim_yazisi(ortalamalar),
             "ms", bool(ortalamalar))
    if ortalamalar:
        eksen.legend(fontsize=8, loc="lower left")

    for sutun, (oyun, baslik, birim, renk) in enumerate([
            ("renk", "Renk hafızası", "seviye", YESIL),
            ("sayi", "Sayı hafızası", "basamak", MOR)]):
        skorlar = defter.skorlar(oyun)[-SON_OYUN:]
        eksen = sekil.add_subplot(alan[1, sutun])
        _ciz(eksen, skorlar, renk)
        _bicimle(eksen, baslik + _egim_yazisi(skorlar), birim, bool(skorlar))
    return sekil
