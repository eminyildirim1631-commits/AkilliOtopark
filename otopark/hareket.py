"""MOG2 ile hareket algılama."""
import cv2


class HareketAlgilayici:
    def __init__(self):
        # MOG2 arka planı öğrenir; arka plana uymayan pikseller harekettir.
        self.mog = cv2.createBackgroundSubtractorMOG2(history=100, varThreshold=40,
                                                      detectShadows=True)
        self.cekirdek = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))

    def uygula(self, kare):
        maske = self.mog.apply(kare, learningRate=0.02)
        # Gölgeler 127 değerindedir, sadece gerçek hareketi (255) tutuyoruz.
        _, maske = cv2.threshold(maske, 200, 255, cv2.THRESH_BINARY)
        # Açma (morfoloji): küçük gürültü noktalarını yok eder.
        return cv2.morphologyEx(maske, cv2.MORPH_OPEN, self.cekirdek)
