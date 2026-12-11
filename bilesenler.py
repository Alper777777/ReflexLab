"""Yuvarlatılmış buton/kart bileşeni ve ortak sayfa sınıfı."""

import tkinter as tk

from tema import FONT, KOYU_METIN, MAVI, METIN, SOLUK, ZEMIN


class Yuvarlak(tk.Canvas):
    """Yuvarlak köşeli buton. komut verilmezse bilgi kartı gibi davranır."""

    def __init__(self, ust, metin="", renk=MAVI, yazi_rengi=KOYU_METIN, komut=None,
                 genislik=200, yukseklik=48, boyut=12):
        olcek = ust.winfo_fpixels("1i") / 96  # Windows ekran ölçeklemesi
        super().__init__(ust, width=int(genislik * olcek), height=int(yukseklik * olcek),
                         bg=ust["bg"], highlightthickness=0)
        self.olcek = olcek
        self.metin, self.renk, self.yazi_rengi, self.komut = metin, renk, yazi_rengi, komut
        self.boyut = boyut
        self.cerceve = ""
        self.aktif = True
        self.bind("<Configure>", lambda _: self.ciz())
        self.bind("<ButtonPress-1>", self._tiklandi)
        if komut:
            self.config(cursor="hand2")

    def _tiklandi(self, _olay):
        if self.komut and self.aktif:
            self.komut()

    def ayarla(self, **degisenler):
        """metin, renk, yazi_rengi veya cerceve değiştirip yeniden çizer."""
        for ad, deger in degisenler.items():
            setattr(self, ad, deger)
        self.ciz()

    def ciz(self):
        self.delete("all")
        g = self.winfo_width() if self.winfo_width() > 1 else int(self["width"])
        y = self.winfo_height() if self.winfo_height() > 1 else int(self["height"])
        k = 2
        r = min(18 * self.olcek, (g - 2 * k) / 2, (y - 2 * k) / 2)
        x1, y1, x2, y2 = k, k, g - k, y - k
        noktalar = [x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1,
                    x2, y1 + r, x2, y1 + r, x2, y2 - r, x2, y2 - r, x2, y2,
                    x2 - r, y2, x2 - r, y2, x1 + r, y2, x1 + r, y2, x1, y2,
                    x1, y2 - r, x1, y2 - r, x1, y1 + r, x1, y1 + r, x1, y1]
        self.create_polygon(noktalar, smooth=True, fill=self.renk,
                            outline=self.cerceve or self.renk, width=3)
        self.create_text(g / 2, y / 2, text=self.metin, fill=self.yazi_rengi,
                         font=(FONT, self.boyut, "bold"), width=g - 16, justify="center")


def etiket(ust, metin="", boyut=11, renk=METIN, kalin=False):
    return tk.Label(ust, text=metin, bg=ust["bg"], fg=renk, justify="center",
                    font=(FONT, boyut, "bold" if kalin else "normal"))


class Sayfa(tk.Frame):
    """Her bölümün temel sınıfı: başlık, açıklama ve zamanlayıcı yönetimi."""

    def __init__(self, ust, defter, baslik, aciklama):
        super().__init__(ust, bg=ZEMIN)
        self.defter = defter
        self._zamanlar = []
        etiket(self, baslik, 18, kalin=True).pack(pady=(10, 0))
        etiket(self, aciklama, 10, SOLUK).pack(pady=(0, 8))

    def sonra(self, ms, islev):
        self._zamanlar.append(self.after(ms, islev))

    def zamanlayicilari_durdur(self):
        for kimlik in self._zamanlar:
            self.after_cancel(kimlik)
        self._zamanlar.clear()

    def kaydet(self, oyun, skor, sureler=()):
        if not self.defter.ekle(oyun, skor, sureler):
            self.winfo_toplevel().kayit_uyarisi()

    def goster(self):
        """Sayfa açıldığında çağrılır."""

    def iptal(self):
        """Başka sayfaya geçilince yarım kalan oyunu durdurur."""
