"""Canny ve Hough ile park çizgilerini bulur."""
import cv2
import numpy as np


def cizgileri_bul(kare):
    """Canny kenarlarını ve bulunan düz çizgileri döndürür."""
    gri = cv2.GaussianBlur(cv2.cvtColor(kare, cv2.COLOR_BGR2GRAY), (5, 5), 0)
    kenar = cv2.Canny(gri, 60, 160)
    cizgi = cv2.HoughLinesP(kenar, 1, np.pi / 180, 40, minLineLength=40, maxLineGap=15)
    return kenar, [] if cizgi is None else [tuple(map(int, c)) for c in cizgi.reshape(-1, 4)]


def yerleri_tahmin_et(bos_otopark, en_az=50, en_cok=200):
    """BOŞ otopark görüntüsünde dik çizgilerin arasını park yeri sayar."""
    dik = []
    for x1, y1, x2, y2 in cizgileri_bul(bos_otopark)[1]:
        if abs(x1 - x2) <= 4:
            dik.append(((x1 + x2) / 2, min(y1, y2), max(y1, y2)))

    # Aynı boyalı çizginin iki kenarı ve parçaları tek çizgide birleştirilir.
    gruplar = []
    for x, ust, alt in sorted(dik):
        for g in gruplar:
            if abs(g[0] - x) < 15 and ust < g[2] + 40 and alt > g[1] - 40:
                g[:] = [(g[0] + x) / 2, min(g[1], ust), max(g[2], alt)]
                break
        else:
            gruplar.append([x, ust, alt])

    yerler = []
    for g in gruplar:
        sagdakiler = [k for k in gruplar if en_az < k[0] - g[0] < en_cok
                      and min(k[2], g[2]) - max(k[1], g[1]) > 0.7 * (g[2] - g[1])]
        if sagdakiler:
            k = min(sagdakiler, key=lambda s: s[0])
            ust, alt = max(g[1], k[1]), min(g[2], k[2])
            yerler.append([round(g[0]), round(ust), round(k[0] - g[0]), round(alt - ust)])
    orta = bos_otopark.shape[0] / 2
    return sorted(yerler, key=lambda y: (y[1] > orta, y[0]))
