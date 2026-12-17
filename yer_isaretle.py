"""Park yerlerini işaretleme aracı

    python yer_isaretle.py                        örnek otoparkı düzenle
    python yer_isaretle.py --kaynak 0 --ad masa   kameradan yeni otopark (BOŞken çek)
"""
import argparse
import json
import os
import cv2
from otopark import ayarlar  # proje klasörüne geçer
from otopark.cizgi import yerleri_tahmin_et

PENCERE = "Park yerlerini isaretle"


def kare_al(kaynak):
    """Kameradan BOŞLUK'a basınca, videodan ilk kareyi alır."""
    canli = kaynak.isdigit()
    video = cv2.VideoCapture(int(kaynak) if canli else kaynak)
    while True:
        var, kare = video.read()
        if not var:
            raise SystemExit(f"Goruntu alinamadi: {kaynak}")
        if kare.shape[1] > 960:
            kare = cv2.resize(kare, (960, round(kare.shape[0] * 960 / kare.shape[1])))
        if not canli:
            break
        ekran = kare.copy()
        cv2.putText(ekran, "Otopark BOSKEN BOSLUK tusuna bas", (12, 28), 0, 0.7, (0, 210, 255), 2)
        cv2.imshow(PENCERE, ekran)
        if cv2.waitKey(1) & 0xFF == ord(" "):
            break
    video.release()
    return kare


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--kaynak", help="kamera numarasi ya da video")
    p.add_argument("--ad", default="otopark")
    a = p.parse_args()
    resim_yolu, json_yolu = f"veri/{a.ad}.png", f"veri/{a.ad}.json"

    yerler = []
    if a.kaynak is None:
        resim = cv2.imread(resim_yolu)
        if resim is None:
            raise SystemExit(f"{resim_yolu} yok. --kaynak 0 ekleyerek kameradan cek.")
        if os.path.exists(json_yolu):
            with open(json_yolu) as d:
                yerler = json.load(d)
    else:
        resim = kare_al(a.kaynak)

    secim = {"bas": None, "son": None}

    def fare(olay, x, y, *_):
        if olay == cv2.EVENT_LBUTTONDOWN:
            secim.update(bas=(x, y), son=(x, y))
        elif olay == cv2.EVENT_MOUSEMOVE and secim["bas"]:
            secim["son"] = (x, y)
        elif olay == cv2.EVENT_LBUTTONUP and secim["bas"]:
            (x1, y1), secim["bas"] = secim["bas"], None
            if abs(x - x1) > 15 and abs(y - y1) > 15:
                yerler.append([min(x, x1), min(y, y1), abs(x - x1), abs(y - y1)])
        elif olay == cv2.EVENT_RBUTTONDOWN:
            yerler[:] = [k for k in yerler
                         if not (k[0] < x < k[0] + k[2] and k[1] < y < k[1] + k[3])]

    cv2.namedWindow(PENCERE)
    cv2.setMouseCallback(PENCERE, fare)
    print("Sol tusla surukle: ekle | sag tik: sil | O: otomatik bul (Hough) | T: temizle | S: kaydet | Q: cik")
    while True:
        ekran = resim.copy()
        for i, (x, y, w, h) in enumerate(yerler, 1):
            cv2.rectangle(ekran, (x, y), (x + w, y + h), (0, 210, 255), 2)
            cv2.putText(ekran, str(i), (x + 8, y + 24), 0, 0.7, (0, 210, 255), 2)
        if secim["bas"]:
            cv2.rectangle(ekran, secim["bas"], secim["son"], (255, 255, 255), 1)
        cv2.imshow(PENCERE, ekran)
        tus = cv2.waitKey(20) & 0xFF
        if tus == ord("o"):
            yerler[:] = yerleri_tahmin_et(resim)
            print(f"Hough ile {len(yerler)} yer bulundu.")
        elif tus == ord("t"):
            yerler.clear()
        elif tus == ord("s"):
            cv2.imwrite(resim_yolu, resim)
            with open(json_yolu, "w") as d:
                json.dump(yerler, d)
            print(f"{len(yerler)} yer kaydedildi. Simdi: python main.py --ad {a.ad}"
                  + (f" --kaynak {a.kaynak}" if a.kaynak else ""))
            break
        elif tus in (ord("q"), 27):
            break
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
