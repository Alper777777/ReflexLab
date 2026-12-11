"""ReflexLab - Refleks ve Hafıza Testi. Çalıştırmak için: python main.py"""

import ctypes
import tkinter as tk
from tkinter import messagebox, ttk

from bilesenler import Yuvarlak, etiket
from istatistik import IstatistikSayfasi
from refleks import RefleksSayfasi
from renk_hafizasi import RenkSayfasi
from sayi_hafizasi import SayiSayfasi
from ses import ses
from tema import KART, KART2, KOYU_METIN, MAVI, METIN, MOR, TURUNCU, YESIL, ZEMIN
from veri import KayitDefteri

BOLUMLER = [("Refleks", MAVI, RefleksSayfasi), ("Renk", YESIL, RenkSayfasi),
            ("Sayı", MOR, SayiSayfasi), ("İstatistik", TURUNCU, IstatistikSayfasi)]


class ReflexLab(tk.Tk):
    def __init__(self, defter=None):
        super().__init__()
        self.title("ReflexLab – Refleks ve Hafıza Testi")
        self.configure(bg=ZEMIN)
        olcek = self.winfo_fpixels("1i") / 96
        genislik = min(int(760 * olcek), self.winfo_screenwidth() - 40)
        yukseklik = min(int(700 * olcek), self.winfo_screenheight() - 80)
        self.geometry(f"{genislik}x{yukseklik}")
        self.minsize(min(int(620 * olcek), genislik), min(int(640 * olcek), yukseklik))
        self._stil()

        defter = defter or KayitDefteri()
        etiket(self, "⚡ ReflexLab", 20, kalin=True).pack(pady=(10, 4))
        ses.hazirla()
        self.ses_tusu = Yuvarlak(self, "🔊 Ses açık", KART, METIN, komut=self.ses_degistir,
                                 genislik=120, yukseklik=34, boyut=9)
        self.ses_tusu.place(relx=1.0, x=-16, y=10, anchor="ne")
        menu = tk.Frame(self, bg=ZEMIN)
        menu.pack(fill="x", padx=16)
        govde = tk.Frame(self, bg=ZEMIN)
        govde.pack(fill="both", expand=True, padx=16, pady=(0, 10))
        govde.rowconfigure(0, weight=1)
        govde.columnconfigure(0, weight=1)

        self.sayfalar, self.sekmeler = [], []
        for i, (ad, renk, sinif) in enumerate(BOLUMLER):
            menu.columnconfigure(i, weight=1, uniform="menu")
            sekme = Yuvarlak(menu, ad, KART, METIN, komut=lambda i=i: self.sayfa_ac(i),
                             genislik=120, yukseklik=42, boyut=11)
            sekme.grid(row=0, column=i, sticky="ew", padx=3)
            self.sekmeler.append((sekme, renk))
            sayfa = sinif(govde, defter)
            sayfa.grid(row=0, column=0, sticky="nsew")
            self.sayfalar.append(sayfa)

        self.aktif = None
        self.bosluk_basili = False
        self.bind("<KeyPress-space>", self._bosluk)
        self.bind("<KeyRelease-space>", lambda _: setattr(self, "bosluk_basili", False))
        self.sayfa_ac(0)
        ses.muzik_baslat()  # uygulama açılır açılmaz müzik başlasın

    def _stil(self):
        stil = ttk.Style(self)
        stil.theme_use("clam")
        stil.configure("TNotebook", background=ZEMIN, borderwidth=0)
        stil.configure("TNotebook.Tab", background=KART, foreground=METIN, padding=(14, 5))
        stil.map("TNotebook.Tab", background=[("selected", KART2)])
        satir = int(26 * self.winfo_fpixels("1i") / 96)
        stil.configure("Treeview", background=KART, fieldbackground=KART,
                       foreground=METIN, rowheight=satir)
        stil.configure("Treeview.Heading", background=KART2, foreground=METIN)

    def sayfa_ac(self, i):
        if i == self.aktif:
            return
        if self.aktif is not None:
            self.sayfalar[self.aktif].iptal()
            ses.muzik_durdur()
        self.aktif = i
        for n, (sekme, renk) in enumerate(self.sekmeler):
            secili = n == i
            sekme.ayarla(renk=renk if secili else KART, yazi_rengi=KOYU_METIN if secili else METIN)
        self.sayfalar[i].tkraise()
        self.sayfalar[i].goster()
        self.focus_set()

    def ses_degistir(self):
        self.ses_tusu.ayarla(metin="🔊 Ses açık" if ses.degistir() else "🔇 Ses kapalı")

    def _bosluk(self, _olay):
        # Tuş basılı tutulunca oluşan tekrarları yok say
        if self.aktif == 0 and not self.bosluk_basili:
            self.bosluk_basili = True
            self.sayfalar[0].bas()

    def kayit_uyarisi(self):
        messagebox.showwarning("Kayıt yapılamadı",
                               "Sonuç dosyaya yazılamadı. kayitlar.csv başka bir programda açık olabilir.")


if __name__ == "__main__":
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)  # Windows'ta net yazı
    except (AttributeError, OSError):
        pass
    ReflexLab().mainloop()
