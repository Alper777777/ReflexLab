import tempfile
import unittest
from pathlib import Path

from oyun_mantigi import dizi_uzat, egim, en_iyi, ortalama, rastgele_bekleme, sayi_uret
from ses import sesleri_uret
from veri import KayitDefteri


class MantikTestleri(unittest.TestCase):
    def test_hesaplamalar(self):
        self.assertEqual(ortalama([200, 300]), 250)
        self.assertEqual(en_iyi([300, 200]), 200)
        self.assertIsNone(ortalama([]))
        self.assertIsNone(en_iyi([]))

    def test_egim(self):
        self.assertAlmostEqual(egim([300, 280, 260]), -20)
        self.assertIsNone(egim([300]))

    def test_sesler(self):
        for ad, dizi in sesleri_uret().items():
            self.assertTrue(0 < abs(dizi).max() <= 1, ad)

    def test_rastgele_degerler(self):
        self.assertTrue(1500 <= rastgele_bekleme() <= 4000)
        self.assertEqual(len(dizi_uzat([1, 2])), 3)
        sayi = sayi_uret(8)
        self.assertTrue(len(sayi) == 8 and sayi.isdigit())


class KayitTestleri(unittest.TestCase):
    def setUp(self):
        self.klasor = tempfile.TemporaryDirectory()
        self.dosya = Path(self.klasor.name) / "kayitlar.csv"

    def tearDown(self):
        self.klasor.cleanup()

    def test_kaydet_ve_oku(self):
        defter = KayitDefteri(self.dosya)
        defter.ekle("refleks", 250, [200, 300])
        defter.ekle("renk", 4)
        ozet = KayitDefteri(self.dosya).istatistik()
        self.assertEqual(ozet, {"toplam": 2, "ort_refleks": 250, "en_iyi_refleks": 200,
                                "renk_rekor": 4, "sayi_rekor": 0})

    def test_bozuk_dosya_yedeklenir(self):
        self.dosya.write_text("bozuk;veri\n", encoding="utf-8")
        self.assertEqual(KayitDefteri(self.dosya).istatistik()["toplam"], 0)
        self.assertTrue(self.dosya.with_suffix(".bozuk.csv").exists())


if __name__ == "__main__":
    unittest.main()
