"""Park yerinin boş mu dolu mu olduğuna karar veren bölüm (projenin kalbi)."""
import cv2
from . import ayarlar as A


def goruntuyu_hazirla(kare):
    """Renkli kare -> gri -> bulanık -> siyah-beyaz."""
    gri = cv2.cvtColor(kare, cv2.COLOR_BGR2GRAY)
    bulanik = cv2.GaussianBlur(gri, (A.BULANIKLIK, A.BULANIKLIK), 0)
    # Her piksel kendi çevresinin ortalamasıyla karşılaştırılır.
    # Bu yüzden ışık yavaşça değişse de sonuç bozulmaz.
    esik = cv2.adaptiveThreshold(bulanik, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                                 cv2.THRESH_BINARY_INV, A.BLOK, A.SABIT)
    esik = cv2.medianBlur(esik, 5)      # tek tük kalan noktaları siler
    return bulanik, esik


def beyaz_orani(resim, yer):
    """Park yerinin iç kısmında beyaz piksellerin oranı (0 ile 1 arası)."""
    x, y, w, h = yer
    px, py = int(w * A.KENAR_PAYI), int(h * A.KENAR_PAYI)
    parca = resim[max(y + py, 0):y + h - py, max(x + px, 0):x + w - px]
    return cv2.countNonZero(parca) / parca.size if parca.size else 0.0


class ParkYeri:
    """Tek bir park yerinin konumu ve durumu."""

    def __init__(self, no, kutu):
        self.no, self.kutu = no, kutu
        self.dolu = None        # None: henüz karar verilmedi
        self.oran = 0.0
        self.hareketli = False
        self.sayac = 0

    def guncelle(self, esik, hareket):
        """Yeni kareye göre durumu günceller. Durum değiştiyse True döner."""
        self.oran = beyaz_orani(esik, self.kutu)
        self.hareketli = beyaz_orani(hareket, self.kutu) > A.HAREKET_SINIRI
        yeni = self.oran > A.DOLU_SINIRI

        if self.dolu is None:           # ilk kare: doğrudan karar ver
            self.dolu = yeni
            return False
        if self.hareketli or yeni == self.dolu:
            self.sayac = 0              # hareket varsa bekle, aynıysa işlem yok
            return False
        self.sayac += 1
        if self.sayac < A.KARAR_KARESI:
            return False
        self.dolu, self.sayac = yeni, 0
        return True
