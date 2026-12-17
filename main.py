"""AKILLI OTOPARK - ana program

    python main.py                          örnek video
    python main.py --kaynak 0 --ad masa     kamera (önce yer_isaretle.py ile yerleri işaretle)
"""
import argparse
import csv
import time
import cv2
from otopark import ayarlar  # proje klasörüne geçer
from otopark.arac_tanima import AracTaniyici, kutulari_ciz
from otopark.sistem import OtoparkSistemi

TUSLAR = """
 1 sonuc   2 gri+gauss   3 esikleme   4 hareket   5 canny+hough
 BOSLUK duraklat   H hizalama ac/kapat   + / - dolu siniri
 D derin ogrenme (SSD) ile arac/insan ara (gercek goruntude)
 R ekran goruntusu al   Q cikis
"""


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--kaynak", default="veri/otopark.mp4", help="video yolu ya da kamera numarasi")
    p.add_argument("--ad", default="otopark", help="isaretlenen otoparkin adi")
    a = p.parse_args()

    sistem = OtoparkSistemi(a.ad)
    canli = a.kaynak.isdigit()
    video = cv2.VideoCapture(int(a.kaynak) if canli else a.kaynak)
    if not video.isOpened():
        raise SystemExit(f"Kaynak acilamadi: {a.kaynak}")
    fps = video.get(cv2.CAP_PROP_FPS) or 25
    print(TUSLAR)

    gorunum, durdu, taniyici, kare_no, basla = 1, False, None, 0, time.time()
    with open("cikti/kayit.csv", "w", newline="", encoding="utf-8-sig") as dosya:
        kayit = csv.writer(dosya, delimiter=";")
        kayit.writerow(["saniye", "park_yeri", "olay", "bos_yer"])
        while True:
            t0 = time.time()
            if not durdu:
                var, kare = video.read()
                if not var:
                    if canli or kare_no == 0:
                        break
                    # Video bitti: baştan, temiz bir sistemle tekrar oynat.
                    video.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    acik = sistem.hizalama_acik
                    sistem, kare_no = OtoparkSistemi(a.ad), 0
                    sistem.hizalama_acik = acik
                    continue
                saniye = time.time() - basla if canli else kare_no / fps
                kare_no += 1
                for y in sistem.isle(kare):
                    olay = "doldu" if y.dolu else "bosaldi"
                    print(f"{saniye:6.1f} sn  {y.no}. yer {olay}  (bos: {len(sistem.bos_yerler)})")
                    kayit.writerow([f"{saniye:.1f}", y.no, olay, len(sistem.bos_yerler)])

            resim = sistem.ciz(gorunum)
            cv2.imshow("Akilli Otopark", resim)
            bekle = 1 if canli else max(1, int(1000 / fps - (time.time() - t0) * 1000))
            tus = cv2.waitKey(bekle) & 0xFF
            if tus in (ord("q"), 27) or cv2.getWindowProperty("Akilli Otopark", cv2.WND_PROP_VISIBLE) < 1:
                break
            if ord("1") <= tus <= ord("5"):
                gorunum = tus - ord("0")
            elif tus == ord(" "):
                durdu = not durdu
            elif tus == ord("h"):
                sistem.hizalama_acik = not sistem.hizalama_acik
            elif tus in (ord("+"), ord("-")):
                ayarlar.DOLU_SINIRI = max(0.01, ayarlar.DOLU_SINIRI + (0.01 if tus == ord("+") else -0.01))
                print(f"Dolu siniri: %{ayarlar.DOLU_SINIRI * 100:.0f}")
            elif tus == ord("r"):
                cv2.imwrite(f"cikti/ekran_{int(time.time())}.png", resim)
                print("Ekran goruntusu cikti klasorune kaydedildi.")
            elif tus == ord("d"):
                taniyici = taniyici or AracTaniyici()
                bulunan = taniyici.bul(sistem.kare)
                print("SSD:", ", ".join(f"{ad} %{g * 100:.0f}" for ad, g, _ in bulunan) or "bir sey bulamadi")
                cv2.imshow("SSD sonucu", kutulari_ciz(sistem.kare.copy(), bulunan))
    video.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
