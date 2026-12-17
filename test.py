"""Sistemi örnek videoda gerçek durumla karşılaştırır (pencere açmaz).

    python test.py
"""
import json
import cv2
from otopark import ayarlar  # proje klasörüne geçer
from otopark.sistem import OtoparkSistemi


def olc(hizalama):
    with open("veri/gercek.json") as d:
        gercek = json.load(d)
    sistem = OtoparkSistemi()
    sistem.hizalama_acik = hizalama
    video = cv2.VideoCapture("veri/otopark.mp4")
    fps, k, dogru, toplam = video.get(cv2.CAP_PROP_FPS), 0, 0, 0
    while True:
        var, kare = video.read()
        if not var:
            return 100 * dogru / toplam
        sistem.isle(kare)
        sn = k / fps
        k += 1
        for y in sistem.yerler:
            dolu = any(g["yer"] == y.no and g["bas"] <= sn < g["son"] for g in gercek)
            dogru += dolu == y.dolu
            toplam += 1


if __name__ == "__main__":
    print(f"Hizalama acik : %{olc(True):.1f} dogru")
    print(f"Hizalama kapali: %{olc(False):.1f} dogru")
