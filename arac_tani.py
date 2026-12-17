"""SSD'yi gerçek görüntüde dener: kamera ya da fotoğraf

    python arac_tani.py                  kamera (insanı ya da arabayı tanır)
    python arac_tani.py --resim a.jpg    proje klasöründeki fotoğraf
"""
import argparse
import cv2
from otopark.arac_tanima import AracTaniyici, kutulari_ciz

p = argparse.ArgumentParser()
p.add_argument("--resim")
p.add_argument("--kamera", type=int, default=0)
a = p.parse_args()
taniyici = AracTaniyici()

if a.resim:
    kare = cv2.imread(a.resim)
    if kare is None:
        raise SystemExit(f"Resim acilamadi: {a.resim}")
    cv2.imshow("SSD", kutulari_ciz(kare, taniyici.bul(kare)))
    cv2.waitKey(0)
else:
    video = cv2.VideoCapture(a.kamera)
    print("Cikis: Q")
    while True:
        var, kare = video.read()
        if not var:
            print("Kameradan goruntu alinamadi.")
            break
        cv2.imshow("SSD", kutulari_ciz(kare, taniyici.bul(kare)))
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
    video.release()
cv2.destroyAllWindows()
