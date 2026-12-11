"""Refleks testi sayfası."""

import time

from bilesenler import Sayfa, Yuvarlak, etiket
from oyun_mantigi import TUR_SAYISI, en_iyi, ortalama, rastgele_bekleme
from ses import ses
from tema import BORDO, KART2, KOYU_METIN, METIN, TURUNCU, YESIL


class RefleksSayfasi(Sayfa):
    def __init__(self, ust, defter):
        super().__init__(ust, defter, "Refleks Testi",
                         "Alan yeşile döndüğü anda tıkla veya boşluk tuşuna bas. 5 tur oynanır.")
        self.durum = "hazir"
        self.sureler = []
        self.baslangic = 0.0
        self.kilit = 0.0
        self.bilgi = etiket(self, "", 11, kalin=True)
        self.bilgi.pack()
        self.turlar = etiket(self, "", 10)
        self.turlar.pack(side="bottom", pady=(0, 8))  # önce yerleşir, kırpılmaz
        self.alan = Yuvarlak(self, renk=KART2, yazi_rengi=METIN, komut=self.bas,
                             yukseklik=300, boyut=22)
        self.alan.pack(fill="both", expand=True, pady=8)
        self._sifirla()

    def _goster_durum(self, durum, metin, renk, yazi=METIN):
        self.durum = durum
        self.alan.ayarla(metin=metin, renk=renk, yazi_rengi=yazi)

    def _ozet(self):
        ort, iyi = ortalama(self.sureler), en_iyi(self.sureler)
        self.bilgi.config(text=f"Tur: {len(self.sureler)} / {TUR_SAYISI}    "
                               f"Ortalama: {f'{ort} ms' if ort else '–'}    "
                               f"En iyi: {f'{iyi} ms' if iyi else '–'}")
        self.turlar.config(text="   ".join(f"{i}. {s} ms" for i, s in enumerate(self.sureler, 1)))

    def _sifirla(self):
        self.sureler = []
        self._ozet()
        self._goster_durum("hazir", "Başlamak için tıkla", KART2)

    def _tur_baslat(self):
        self._goster_durum("bekle", "Bekle...", BORDO)
        self.sonra(rastgele_bekleme(), self._yesil)

    def _yesil(self):
        self._goster_durum("simdi", "TIKLA!", YESIL, KOYU_METIN)
        self.update_idletasks()  # renk ekrana çizildikten sonra süreyi başlat
        self.baslangic = time.perf_counter()

    def bas(self):
        simdi = time.perf_counter()
        if simdi < self.kilit:  # yanlışlıkla çift tıklamayı yok say
            return
        self.kilit = simdi + 0.1

        if self.durum in ("hazir", "bitti"):
            self._sifirla()
            ses.muzik_baslat()
            self._tur_baslat()
        elif self.durum == "bekle":
            self.zamanlayicilari_durdur()
            ses.cal("yanlis")
            self._goster_durum("erken", "Çok erken!\nTuru tekrarlamak için tıkla", TURUNCU, KOYU_METIN)
            self.kilit = simdi + 0.4
        elif self.durum == "simdi":
            self._olc(simdi)
        else:  # "erken" veya "sonraki"
            self._tur_baslat()

    def _olc(self, simdi):
        sure = round((simdi - self.baslangic) * 1000)
        self.sureler.append(sure)
        self.kilit = simdi + 0.4
        self._ozet()
        if len(self.sureler) < TUR_SAYISI:
            ses.cal("dogru")
            self._goster_durum("sonraki", f"{sure} ms\nSonraki tur için tıkla", KART2)
            return
        ses.muzik_durdur()
        ses.cal("bitis")
        ort = ortalama(self.sureler)
        self._goster_durum("bitti", f"Ortalama {ort} ms\nEn iyi {en_iyi(self.sureler)} ms\n"
                                    "Yeniden oynamak için tıkla", KART2)
        self.kaydet("refleks", ort, self.sureler)

    def iptal(self):
        self.zamanlayicilari_durdur()
        if self.durum not in ("hazir", "bitti"):
            self._sifirla()
