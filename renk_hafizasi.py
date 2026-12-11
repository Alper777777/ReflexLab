"""Renk hafızası sayfası."""

import tkinter as tk

from bilesenler import Sayfa, Yuvarlak, etiket
from oyun_mantigi import dizi_uzat
from ses import ses
from tema import METIN, YESIL, ZEMIN

# (ad, sönük renk, parlak renk)
RENKLER = [("Yeşil", "#1d6b5e", "#3dffae"), ("Mavi", "#2c4c96", "#6aa8ff"),
           ("Mor", "#554596", "#c19cff"), ("Turuncu", "#7d5f42", "#ffc45c")]


class RenkSayfasi(Sayfa):
    def __init__(self, ust, defter):
        super().__init__(ust, defter, "Renk Hafızası",
                         "Yanan renkleri izle ve aynı sırayla tekrar et.")
        self.dizi, self.sira, self.skor = [], 0, 0
        self.oynuyor = self.sira_oyuncuda = False
        self.bilgi = etiket(self, "", 11, kalin=True)
        self.bilgi.pack()
        self.durum = etiket(self, "", 13, kalin=True)
        self.durum.pack(pady=6)

        izgara = tk.Frame(self, bg=ZEMIN)
        izgara.pack()
        self.tuslar = []
        for i, (ad, sonuk, _) in enumerate(RENKLER):
            tus = Yuvarlak(izgara, ad, sonuk, METIN, komut=lambda i=i: self.sec(i),
                           genislik=150, yukseklik=110)
            tus.grid(row=i // 2, column=i % 2, padx=5, pady=5)
            self.tuslar.append(tus)

        self.baslat_tusu = Yuvarlak(self, "Oyunu Başlat", YESIL, komut=self.baslat,
                                    genislik=260)
        self.baslat_tusu.pack(pady=10)
        self.goster()
        self.durum.config(text="Hazır olduğunda başlat.")

    def goster(self):
        self.bilgi.config(text=f"Seviye: {len(self.dizi) or '–'}    Skor: {self.skor}    "
                               f"Rekor: {self.defter.rekor('renk')}")

    def baslat(self):
        if self.oynuyor:
            return
        self.dizi, self.skor, self.oynuyor = [], 0, True
        self.baslat_tusu.pack_forget()
        ses.muzik_baslat()
        self._yeni_seviye()

    def _yeni_seviye(self):
        self.zamanlayicilari_durdur()
        self._sondur()
        self.sira_oyuncuda = False
        self.dizi = dizi_uzat(self.dizi)
        self.sira = 0
        self.goster()
        self.durum.config(text="İzle...")
        adim = max(380, 700 - len(self.dizi) * 25)
        for n, renk in enumerate(self.dizi):
            self.sonra(600 + n * adim, lambda r=renk, s=int(adim * 0.65): self._yak(r, s))
        self.sonra(600 + len(self.dizi) * adim, self._oyuncu_sirasi)

    def _oyuncu_sirasi(self):
        self.sira_oyuncuda = True
        self.durum.config(text="Sıra sende!")

    def _yak(self, i, ms, sesli=True):
        if sesli:
            ses.cal(f"renk{i}")
        self.tuslar[i].ayarla(renk=RENKLER[i][2], yazi_rengi="#07102b", cerceve="white")
        self.sonra(ms, lambda: self._sondur_tek(i))

    def _sondur_tek(self, i):
        self.tuslar[i].ayarla(renk=RENKLER[i][1], yazi_rengi=METIN, cerceve="")

    def _sondur(self):
        for i in range(len(self.tuslar)):
            self._sondur_tek(i)

    def sec(self, i):
        if not self.sira_oyuncuda:
            return
        yanlis = self.dizi[self.sira] != i
        self._yak(i, 220, sesli=not yanlis)
        if yanlis:
            ses.cal("yanlis")
            dogru = RENKLER[self.dizi[self.sira]][0]
            self._bitir(f"Yanlış! Doğrusu {dogru} idi. Skorun: {self.skor}")
            self.kaydet("renk", self.skor)
            self.goster()
            return
        self.sira += 1
        self.durum.config(text=f"{self.sira} / {len(self.dizi)}")
        if self.sira == len(self.dizi):
            self.skor = len(self.dizi)
            self.sira_oyuncuda = False
            self.durum.config(text="Doğru!")
            self.sonra(250, lambda: ses.cal("dogru"))
            self.goster()
            self.sonra(700, self._yeni_seviye)

    def _bitir(self, mesaj):
        self.oynuyor = self.sira_oyuncuda = False
        ses.muzik_durdur()
        self.durum.config(text=mesaj)
        self.baslat_tusu.ayarla(metin="Tekrar Oyna")
        self.baslat_tusu.pack(pady=10)

    def iptal(self):
        if not self.oynuyor:
            return
        self.zamanlayicilari_durdur()
        self._sondur()
        self.dizi, self.skor = [], 0
        self._bitir("Oyun yarıda kaldı.")
