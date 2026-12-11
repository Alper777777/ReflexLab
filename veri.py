"""Oyun sonuçlarını Pandas ile CSV dosyasında saklar."""

import os
from datetime import datetime
from pathlib import Path

import pandas as pd

from oyun_mantigi import en_iyi, ortalama

SUTUNLAR = ["tarih", "oyun", "skor", "sureler"]
VARSAYILAN_DOSYA = Path(os.environ.get("APPDATA", Path.home())) / "ReflexLab" / "kayitlar.csv"


def sureleri_coz(metin):
    """'250;310' biçimindeki metni [250, 310] listesine çevirir."""
    return [int(parca) for parca in str(metin).split(";") if parca.isdigit()]


class KayitDefteri:
    def __init__(self, dosya=VARSAYILAN_DOSYA):
        self.dosya = Path(dosya)
        self.tablo = self._oku()

    def _oku(self):
        bos = pd.DataFrame(columns=SUTUNLAR)
        if not self.dosya.exists():
            return bos
        try:
            tablo = pd.read_csv(self.dosya, dtype={"sureler": str})
            tablo["skor"] = tablo["skor"].astype(int)
            tablo["sureler"] = tablo["sureler"].fillna("")
            return tablo[SUTUNLAR]
        except (OSError, ValueError, KeyError):
            # Bozuk dosyanın üzerine yazmamak için yedeğini al
            try:
                self.dosya.replace(self.dosya.with_suffix(".bozuk.csv"))
            except OSError:
                pass
            return bos

    def _yaz(self):
        """Başarılıysa True döner (dosya Excel'de açıksa yazılamayabilir)."""
        try:
            self.dosya.parent.mkdir(parents=True, exist_ok=True)
            self.tablo.to_csv(self.dosya, index=False)
            return True
        except OSError:
            return False

    def ekle(self, oyun, skor, sureler=()):
        satir = pd.DataFrame([{
            "tarih": datetime.now().strftime("%d.%m.%Y %H:%M"),
            "oyun": oyun,
            "skor": int(skor),
            "sureler": ";".join(str(s) for s in sureler),
        }])
        self.tablo = satir if self.tablo.empty else pd.concat([self.tablo, satir], ignore_index=True)
        return self._yaz()

    def temizle(self):
        self.tablo = pd.DataFrame(columns=SUTUNLAR)
        return self._yaz()

    def oyunlar(self, oyun):
        return self.tablo[self.tablo["oyun"] == oyun]

    def skorlar(self, oyun):
        return [int(s) for s in self.oyunlar(oyun)["skor"]]

    def rekor(self, oyun):
        return max(self.skorlar(oyun), default=0)

    def istatistik(self):
        tum_sureler = [s for m in self.oyunlar("refleks")["sureler"] for s in sureleri_coz(m)]
        return {
            "toplam": len(self.tablo),
            "ort_refleks": ortalama(tum_sureler),
            "en_iyi_refleks": en_iyi(tum_sureler),
            "renk_rekor": self.rekor("renk"),
            "sayi_rekor": self.rekor("sayi"),
        }
