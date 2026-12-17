"""Kamera kayarsa görüntüyü ORB öznitelikleriyle eski yerine oturtur."""
import cv2
import numpy as np
from . import ayarlar as A


class Hizalayici:
    def __init__(self, referans):
        self.orb = cv2.ORB_create(1500)
        self.eslestirici = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
        gri = cv2.cvtColor(referans, cv2.COLOR_BGR2GRAY)
        self.ref_nokta, self.ref_tanim = self.orb.detectAndCompute(gri, None)
        self.matris = np.float32([[1, 0, 0], [0, 1, 0]])
        self.sayac = 0

    @property
    def kayma(self):
        """Görüntü ortasının kaç piksel kaydığı (ekranda göstermek için)."""
        return float(np.hypot(self.matris[0, 2], self.matris[1, 2]))

    def uygula(self, kare):
        if self.sayac % A.HIZALAMA_ARALIGI == 0:
            self._matrisi_bul(kare)
        self.sayac += 1
        if self.kayma < 1:              # kayma yoksa boşuna işlem yapma
            return kare
        h, w = kare.shape[:2]
        return cv2.warpAffine(kare, self.matris, (w, h), borderMode=cv2.BORDER_REPLICATE)

    def _matrisi_bul(self, kare):
        nokta, tanim = self.orb.detectAndCompute(cv2.cvtColor(kare, cv2.COLOR_BGR2GRAY), None)
        if tanim is None or self.ref_tanim is None:
            return
        esler = sorted(self.eslestirici.match(tanim, self.ref_tanim), key=lambda e: e.distance)[:300]
        if len(esler) < 20:
            return
        simdi = np.float32([nokta[e.queryIdx].pt for e in esler])
        ref = np.float32([self.ref_nokta[e.trainIdx].pt for e in esler])
        # RANSAC yanlış eşleşmeleri (örneğin hareket eden arabaları) eler.
        m, uyan = cv2.estimateAffinePartial2D(simdi, ref, method=cv2.RANSAC,
                                              ransacReprojThreshold=3)
        if m is not None and uyan.sum() >= 15 and 0.8 < np.hypot(m[0, 0], m[1, 0]) < 1.25:
            self.matris = m
