"""Sayı hafızası sayfası."""

import tkinter as tk

from bilesenler import Sayfa, Yuvarlak, etiket
from oyun_mantigi import BASLANGIC_BASAMAK, gosterme_suresi, sayi_uret
from ses import ses
from tema import FONT, KART2, METIN, MOR


class SayiSayfasi(Sayfa):
    def __init__(self, ust, defter):
        super().__init__(ust, defter, "Sayı Hafızası",
                         "Sayıyı ezberle, kaybolunca yaz ve Enter'a bas.")
        self.uzunluk, self.sayi, self.skor = BASLANGIC_BASAMAK, "", 0
        self.oynuyor = self.cevap_bekliyor = False
        self.bilgi = etiket(self, "", 11, kalin=True)
        self.bilgi.pack()

        # Sabit yükseklikli kutu: yazı boyutu değişse de düzen kaymaz
        olcek = self.winfo_fpixels("1i") / 96
        kutu = tk.Frame(self, bg=KART2, height=int(190 * olcek))
        kutu.pack(fill="x", pady=12)
        kutu.pack_propagate(False)
        self.ekran = etiket(kutu, "3 basamakla başlıyoruz.", 14)
        self.ekran.config(wraplength=int(560 * olcek))
        self.ekran.pack(expand=True)

        sadece_rakam = (self.register(lambda m: m == "" or (m.isdigit() and len(m) <= 40)), "%P")
        self.giris = tk.Entry(self, font=("Consolas", 22), justify="center", width=20,
                              bg=KART2, fg=METIN, insertbackground=METIN, relief="flat",
                              highlightthickness=2, highlightcolor=MOR, highlightbackground=MOR,
                              validate="key", validatecommand=sadece_rakam)
        self.giris.bind("<Return>", lambda _: self.kontrol())
        self.giris.bind("<KP_Enter>", lambda _: self.kontrol())
        self.tus = Yuvarlak(self, "Oyunu Başlat", MOR, komut=self._tus_basildi, genislik=260)
        self.tus.pack(pady=10)
        self.goster()

    def goster(self):
        uzunluk = self.uzunluk if self.oynuyor else "–"
        self.bilgi.config(text=f"Basamak: {uzunluk}    Skor: {self.skor}    "
                               f"Rekor: {self.defter.rekor('sayi')}")

    def _mesaj(self, metin, boyut=14):
        self.ekran.config(text=metin, font=(FONT, boyut, "bold"))

    def _tus_basildi(self):
        if self.cevap_bekliyor:
            self.kontrol()
        elif not self.oynuyor:
            self.uzunluk, self.skor, self.oynuyor = BASLANGIC_BASAMAK, 0, True
            ses.muzik_baslat()
            self._yeni_seviye()

    def _yeni_seviye(self):
        self.sayi = sayi_uret(self.uzunluk)
        self.giris.pack_forget()
        self.tus.pack_forget()
        self.goster()
        # Uzun sayılar ekrana sığsın diye yazı küçülür
        self._mesaj(self.sayi, 36 if self.uzunluk <= 12 else 22)
        self.sonra(gosterme_suresi(self.uzunluk), self._cevap_iste)

    def _cevap_iste(self):
        self.cevap_bekliyor = True
        self._mesaj("Gördüğün sayı neydi?")
        self.giris.delete(0, "end")
        self.giris.pack(pady=6)
        self.tus.ayarla(metin="Kontrol Et")
        self.tus.pack(pady=10)
        self.giris.focus_set()

    def kontrol(self):
        cevap = self.giris.get()
        if not self.cevap_bekliyor or not cevap:
            return
        self.cevap_bekliyor = False
        if cevap == self.sayi:
            ses.cal("dogru")
            self.skor = self.uzunluk
            self.uzunluk += 1
            self.giris.pack_forget()
            self.tus.pack_forget()
            self._mesaj("Doğru!", 22)
            self.goster()
            self.sonra(800, self._yeni_seviye)
        else:
            ses.cal("yanlis")
            self._bitir(f"Yanlış!\nDoğru sayı: {self.sayi}\nSenin cevabın: {cevap}\n"
                        f"Skor: {self.skor} basamak")
            self.kaydet("sayi", self.skor)
            self.goster()

    def _bitir(self, mesaj):
        self.oynuyor = self.cevap_bekliyor = False
        ses.muzik_durdur()
        self._mesaj(mesaj)
        self.giris.pack_forget()
        self.tus.pack_forget()
        self.tus.ayarla(metin="Tekrar Oyna")
        self.tus.pack(pady=10)

    def iptal(self):
        if not self.oynuyor:
            return
        self.zamanlayicilari_durdur()
        self.skor = 0
        self._bitir("Oyun yarıda kaldı.")
        self.goster()
