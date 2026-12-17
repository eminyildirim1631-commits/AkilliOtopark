"""Bütün parçaları birleştirir: hizala -> hazırla -> hareket -> karar -> çiz."""
import json
import cv2
from .cizgi import cizgileri_bul
from .hareket import HareketAlgilayici
from .hizalama import Hizalayici
from .tespit import ParkYeri, goruntuyu_hazirla

YESIL, KIRMIZI, SARI, BEYAZ = (70, 200, 70), (60, 60, 230), (0, 210, 255), (255, 255, 255)
YAZI = cv2.FONT_HERSHEY_SIMPLEX


class OtoparkSistemi:
    def __init__(self, ad="otopark"):
        referans = cv2.imread(f"veri/{ad}.png")
        if referans is None:
            raise FileNotFoundError(f"veri/{ad}.png yok. Once yer_isaretle.py calistir.")
        with open(f"veri/{ad}.json", encoding="utf-8") as d:
            self.yerler = [ParkYeri(i, k) for i, k in enumerate(json.load(d), 1)]
        self.boyut = referans.shape[1], referans.shape[0]
        self.hizalayici = Hizalayici(referans)
        self.hareket = HareketAlgilayici()
        self.hizalama_acik = True

    def isle(self, kare):
        """Bir kareyi işler, durumu değişen park yerlerini döndürür."""
        if (kare.shape[1], kare.shape[0]) != self.boyut:
            kare = cv2.resize(kare, self.boyut)
        self.kare = self.hizalayici.uygula(kare) if self.hizalama_acik else kare
        self.bulanik, self.esik = goruntuyu_hazirla(self.kare)
        self.maske = self.hareket.uygula(self.kare)
        return [y for y in self.yerler if y.guncelle(self.esik, self.maske)]

    @property
    def bos_yerler(self):
        return [y for y in self.yerler if not y.dolu]

    def ciz(self, gorunum=1):
        """1 sonuç, 2 gri+bulanık, 3 eşikleme, 4 hareket, 5 Canny+Hough."""
        if gorunum == 5:
            kenar, cizgiler = cizgileri_bul(self.kare)
            resim = cv2.cvtColor(kenar, cv2.COLOR_GRAY2BGR)
            for x1, y1, x2, y2 in cizgiler:
                cv2.line(resim, (x1, y1), (x2, y2), SARI, 2)
        elif gorunum == 1:
            resim = self.kare.copy()
        else:
            secilen = {2: self.bulanik, 3: self.esik, 4: self.maske}[gorunum]
            resim = cv2.cvtColor(secilen, cv2.COLOR_GRAY2BGR)

        if gorunum != 5:
            for y in self.yerler:
                x, ust, w, h = y.kutu
                renk = KIRMIZI if y.dolu else YESIL
                cv2.rectangle(resim, (x + 4, ust + 4), (x + w - 4, ust + h - 4),
                              SARI if y.hareketli else renk, 2)
                yazi = f"{y.no}" if gorunum in (1, 2) else f"{y.no}: %{y.oran * 100:.1f}"
                (gen, _), _ = cv2.getTextSize(yazi, YAZI, 0.5, 1)
                cv2.rectangle(resim, (x + 4, ust + 4), (x + 14 + gen, ust + 24), renk, -1)
                cv2.putText(resim, yazi, (x + 9, ust + 19), YAZI, 0.5, BEYAZ, 1, cv2.LINE_AA)

        bos = self.bos_yerler
        basliklar = {1: "SONUC", 2: "GRI + GAUSS", 3: "UYARLAMALI ESIKLEME",
                     4: "HAREKET (MOG2)", 5: "CANNY + HOUGH"}
        cv2.rectangle(resim, (0, 0), (resim.shape[1], 36), (35, 35, 35), -1)
        cv2.putText(resim, f"Bos: {len(bos)} / {len(self.yerler)}", (12, 25), YAZI, 0.7,
                    YESIL if bos else KIRMIZI, 2, cv2.LINE_AA)
        sag = basliklar[gorunum]
        if self.hizalama_acik and self.hizalayici.kayma >= 1:
            sag = f"kamera kaydi, duzeltildi  |  {sag}"
        elif not self.hizalama_acik:
            sag = f"HIZALAMA KAPALI  |  {sag}"
        (gen, _), _ = cv2.getTextSize(sag, YAZI, 0.55, 1)
        cv2.putText(resim, sag, (resim.shape[1] - gen - 12, 24), YAZI, 0.55, BEYAZ, 1, cv2.LINE_AA)
        return resim
