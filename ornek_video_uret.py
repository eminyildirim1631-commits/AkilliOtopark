"""Örnek otopark videosunu (animasyon) üretir. Video hazır geldiği için çalıştırman gerekmez.
Gerçek durum bilindiğinden (veri/gercek.json) sistemin doğruluğu test.py ile ölçülebilir."""
import json
import cv2
import numpy as np
from otopark import ayarlar  # proje klasörüne geçer
from otopark.cizgi import yerleri_tahmin_et

G, Y, FPS, SURE, SERIT = 960, 540, 25, 48, 270
SOL, EN, UST1, UST2, BOY = 150, 110, 65, 335, 140
rng = np.random.default_rng(7)


def zemin():
    z = np.full((Y, G, 3), (88, 88, 88), np.uint8)
    cv2.rectangle(z, (0, 0), (G, 50), (60, 110, 70), -1)
    cv2.rectangle(z, (0, Y - 50), (G, Y), (60, 110, 70), -1)
    for _ in range(70):     # çalılar: ORB'nin tutunacağı ayrıntılar
        x, y = int(rng.integers(0, G)), int(rng.choice([rng.integers(5, 45), rng.integers(Y - 45, Y - 5)]))
        ton = int(rng.integers(50, 150))
        cv2.circle(z, (x, y), int(rng.integers(4, 13)), (40, ton, 50), -1, cv2.LINE_AA)
    for ust in (UST1, UST2):
        for i in range(7):
            x = SOL + i * EN
            cv2.line(z, (x, ust), (x, ust + BOY), (235, 235, 235), 4)
    for x in range(20, G, 60):
        cv2.line(z, (x, SERIT), (x + 25, SERIT), (200, 200, 200), 2)
    cv2.putText(z, "GIRIS", (20, 320), 0, 0.8, (225, 225, 225), 2, cv2.LINE_AA)
    cv2.putText(z, "CIKIS", (850, 320), 0, 0.8, (225, 225, 225), 2, cv2.LINE_AA)
    doku = cv2.GaussianBlur(rng.normal(0, 14, (Y, G)).astype(np.float32), (3, 3), 0)
    return np.clip(z + doku[..., None], 0, 255).astype(np.uint8)


def araba(renk):
    """Üstten görünen, sağa bakan araba (140x140) ve maskesi."""
    r, m = np.zeros((140, 140, 3), np.uint8), np.zeros((140, 140), np.uint8)
    koyu = tuple(int(c * .6) for c in renk)
    for hedef, deger in ((r, renk), (m, 255)):
        cv2.rectangle(hedef, (24, 42), (116, 98), deger, -1)
        cv2.rectangle(hedef, (14, 52), (126, 88), deger, -1)
        for c in ((24, 52), (24, 88), (116, 52), (116, 88)):
            cv2.circle(hedef, c, 10, deger, -1, cv2.LINE_AA)
    cv2.rectangle(r, (42, 48), (92, 92), koyu, 2)
    cv2.fillConvexPoly(r, np.array([[84, 50], [98, 46], [98, 94], [84, 90]]), (45, 35, 30), cv2.LINE_AA)
    cv2.fillConvexPoly(r, np.array([[46, 50], [34, 47], [34, 93], [46, 90]]), (45, 35, 30), cv2.LINE_AA)
    cv2.rectangle(r, (50, 44), (80, 48), (45, 35, 30), -1)
    cv2.rectangle(r, (50, 92), (80, 96), (45, 35, 30), -1)
    for y in (54, 86):
        cv2.circle(r, (122, y), 4, (200, 250, 255), -1, cv2.LINE_AA)
        cv2.circle(r, (17, y), 3, (40, 40, 220), -1, cv2.LINE_AA)
    return r, m


def koy(kare, sprite, x, y, aci):
    r, m = sprite
    M = cv2.getRotationMatrix2D((70, 70), -aci, 1)
    M[:, 2] += (x - 70, y - 70)
    golge = M.copy(); golge[:, 2] += (5, 6)
    gm = cv2.warpAffine(m, golge, (G, Y))
    kare[gm > 127] = (kare[gm > 127] * 0.55).astype(np.uint8)
    maske = cv2.warpAffine(m, M, (G, Y))
    kare[maske > 127] = cv2.warpAffine(r, M, (G, Y))[maske > 127]


def merkez(no):
    sira, i = divmod(no - 1, 6)
    return SOL + i * EN + EN // 2, (UST1, UST2)[sira] + BOY // 2


def park_yolu(no):
    """Girişten park yerine giden yol: [(x, y, açı), ...], her adım 4 piksel."""
    cx, cy = merkez(no)
    yon = 1 if cy > SERIT else -1
    yol = [(x, SERIT, 0) for x in np.arange(-70, cx - 70, 4.0)]
    for t in np.linspace(0, 1, 28):
        yol.append((cx - 70 * (1 - t) ** 2, SERIT + yon * 60 * t ** 2, yon * 90 * t))
    yol += [(cx, y, yon * 90) for y in np.arange(SERIT + yon * 60, cy, yon * 2.0)]
    return yol + [(cx, cy, yon * 90)]


# (park yeri, renk BGR, geliş sn, gidiş sn); None: videonun başında/sonunda orada
ARABALAR = [
    (1, (60, 60, 200), None, None), (3, (210, 210, 210), None, 14), (4, (150, 80, 40), None, None),
    (8, (40, 40, 40), None, None), (9, (100, 100, 100), None, 33), (11, (50, 160, 210), None, None),
    (6, (190, 120, 50), 2, None), (10, (230, 230, 230), 8, None), (3, (70, 130, 60), 21, None),
    (12, (40, 90, 220), 27, None), (9, (160, 60, 120), 39, None),
]


def main():
    taban, gercek, hazir = zemin(), [], []
    cv2.imwrite("veri/otopark.png", taban)
    yerler = yerleri_tahmin_et(taban)
    with open("veri/otopark.json", "w") as d:
        json.dump(yerler, d)
    print(f"Hough {len(yerler)} park yeri buldu.")
    for no, renk, gelis, gidis in ARABALAR:
        yol = park_yolu(no)
        hazir.append((no, araba(renk), yol, gelis, gidis))
        gercek.append({"yer": no, "bas": 0 if gelis is None else gelis + len(yol) / FPS,
                       "son": SURE if gidis is None else gidis})
    with open("veri/gercek.json", "w") as d:
        json.dump(gercek, d, indent=1)

    video = cv2.VideoWriter("veri/otopark.mp4", cv2.VideoWriter_fourcc(*"mp4v"), FPS, (G, Y))
    for k in range(SURE * FPS):
        kare, sn = taban.copy(), k / FPS
        for no, sprite, yol, gelis, gidis in hazir:
            i = len(yol) - 1 if gelis is None else min(k - gelis * FPS, len(yol) - 1)
            if i < 0:
                continue
            x, y, aci = yol[i]
            if gidis is not None and sn >= gidis:       # geri geri çık, sonra çıkışa git
                g, geri = k - gidis * FPS, yol[::-1]
                serit = next(n for n, a in enumerate(geri) if a[2] == 0)
                if g < serit:
                    x, y, aci = geri[g]
                else:
                    x, y, aci = geri[serit][0] + (g - serit) * 4, SERIT, 0
                if x > G + 70:
                    continue
            koy(kare, sprite, x, y, aci)
        if 16 < sn < 27:        # boş 2 ve 7 numaradan geçen yaya
            t = (sn - 16) / 11
            px, py = int(215 + 10 * np.sin(sn * 5)), int(20 + 500 * t)
            cv2.ellipse(kare, (px, py), (12, 7), 0, 0, 360, (150, 70, 40), -1, cv2.LINE_AA)
            cv2.circle(kare, (px, py), 6, (60, 80, 110), -1, cv2.LINE_AA)
        # Bulut geçer gibi ışık değişimi
        kare = cv2.convertScaleAbs(kare, alpha=1 + 0.18 * np.sin(sn / 48 * 4 * np.pi))
        # 30. saniyede kameraya çarpılmış gibi kayma
        c = np.clip((sn - 30) / 0.4, 0, 1)
        M = cv2.getRotationMatrix2D((G / 2, Y / 2), 1.2 * c, 1)
        M[:, 2] += (24 * c, -14 * c)
        kare = cv2.warpAffine(kare, M, (G, Y), borderMode=cv2.BORDER_REFLECT)
        gurultu = cv2.randn(np.empty((Y, G, 3), np.int16), 0, 4)
        video.write(cv2.add(kare, gurultu, dtype=cv2.CV_8U))
    video.release()


if __name__ == "__main__":
    main()
