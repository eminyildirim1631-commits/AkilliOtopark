"""MobileNet-SSD (derin öğrenme) ile gerçek görüntüde araç ve insan tanıma."""
import os
import cv2
from . import ayarlar as A

SINIFLAR = {2: "bisiklet", 6: "otobus", 7: "araba", 14: "motosiklet", 15: "insan"}


class AracTaniyici:
    def __init__(self):
        yollar = "model/deploy.prototxt", "model/MobileNetSSD_deploy.caffemodel"
        if not all(map(os.path.exists, yollar)):
            raise FileNotFoundError("model klasorundeki SSD dosyalari eksik")
        self.ag = cv2.dnn.readNetFromCaffe(*yollar)

    def bul(self, kare):
        """[(sınıf adı, güven, (x1, y1, x2, y2)), ...] döndürür."""
        h, w = kare.shape[:2]
        # Ağ 300x300 görüntü ister; pikseller -1 ile 1 arasına çekilir.
        self.ag.setInput(cv2.dnn.blobFromImage(cv2.resize(kare, (300, 300)),
                                               0.007843, (300, 300), 127.5))
        sonuc = []
        for _, sinif, guven, x1, y1, x2, y2 in self.ag.forward()[0, 0]:
            if guven > A.GUVEN and int(sinif) in SINIFLAR:
                sonuc.append((SINIFLAR[int(sinif)], float(guven),
                              (int(x1 * w), int(y1 * h), int(x2 * w), int(y2 * h))))
        return sonuc


def kutulari_ciz(kare, sonuclar):
    for ad, guven, (x1, y1, x2, y2) in sonuclar:
        cv2.rectangle(kare, (x1, y1), (x2, y2), (255, 160, 0), 2)
        cv2.putText(kare, f"{ad} %{guven * 100:.0f}", (x1 + 4, max(y1 - 6, 16)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 160, 0), 2, cv2.LINE_AA)
    return kare
