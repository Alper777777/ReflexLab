"""İstatistik sayfası: özet kartları, grafikler ve geçmiş tablosu."""

import tkinter as tk
from tkinter import messagebox, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from bilesenler import Sayfa, Yuvarlak
from grafikler import grafik_olustur
from tema import KART, KART2, METIN, ZEMIN

KARTLAR = [("toplam", "Toplam oyun", ""), ("ort_refleks", "Ort. refleks", " ms"),
           ("en_iyi_refleks", "En iyi refleks", " ms"), ("renk_rekor", "Renk rekoru", ""),
           ("sayi_rekor", "Sayı rekoru", "")]
OYUN_ADLARI = {"refleks": ("Refleks", "ms ort."), "renk": ("Renk hafızası", "seviye"),
               "sayi": ("Sayı hafızası", "basamak")}


class IstatistikSayfasi(Sayfa):
    def __init__(self, ust, defter):
        super().__init__(ust, defter, "İstatistikler", "Sonuçlar bilgisayarında CSV olarak saklanır.")
        serit = tk.Frame(self, bg=ZEMIN)
        serit.pack(fill="x")
        self.kartlar = {}
        for sutun, (anahtar, _, _) in enumerate(KARTLAR):
            serit.columnconfigure(sutun, weight=1, uniform="kart")
            kart = Yuvarlak(serit, renk=KART2, yazi_rengi=METIN, genislik=100,
                            yukseklik=60, boyut=10)
            kart.grid(row=0, column=sutun, sticky="ew", padx=2)
            self.kartlar[anahtar] = kart

        Yuvarlak(self, "Geçmişi Sil", KART2, METIN, komut=self.sil,
                 genislik=160, yukseklik=36, boyut=10).pack(side="bottom", pady=6)

        sekmeler = ttk.Notebook(self)
        sekmeler.pack(fill="both", expand=True, pady=(8, 0))
        self.grafik_alani = tk.Frame(sekmeler, bg=KART)
        gecmis = tk.Frame(sekmeler, bg=KART)
        sekmeler.add(self.grafik_alani, text="Grafikler")
        sekmeler.add(gecmis, text="Geçmiş sonuçlar")
        self.tablo = ttk.Treeview(gecmis, columns=("tarih", "oyun", "sonuc"), show="headings")
        for sutun, baslik in [("tarih", "Tarih"), ("oyun", "Oyun"), ("sonuc", "Sonuç")]:
            self.tablo.heading(sutun, text=baslik)
            self.tablo.column(sutun, anchor="center", width=140)
        kaydirma = ttk.Scrollbar(gecmis, command=self.tablo.yview)
        self.tablo.config(yscrollcommand=kaydirma.set)
        kaydirma.pack(side="right", fill="y")
        self.tablo.pack(fill="both", expand=True)
        self.grafik = None

    def goster(self):
        ozet = self.defter.istatistik()
        for anahtar, ad, birim in KARTLAR:
            deger = ozet[anahtar]
            self.kartlar[anahtar].ayarla(metin=f"{ad}\n" + ("–" if deger is None else f"{deger}{birim}"))

        if self.grafik:
            self.grafik.get_tk_widget().destroy()
        self.grafik = FigureCanvasTkAgg(grafik_olustur(self.defter), master=self.grafik_alani)
        self.grafik.get_tk_widget().pack(fill="both", expand=True)
        self.grafik.draw()

        self.tablo.delete(*self.tablo.get_children())
        for satir in self.defter.tablo.iloc[::-1].itertuples():
            ad, birim = OYUN_ADLARI.get(satir.oyun, (satir.oyun, ""))
            self.tablo.insert("", "end", values=(satir.tarih, ad, f"{satir.skor} {birim}"))

    def sil(self):
        if messagebox.askyesno("Geçmişi Sil", "Tüm sonuçlar silinsin mi?"):
            if not self.defter.temizle():
                self.winfo_toplevel().kayit_uyarisi()
            self.goster()
