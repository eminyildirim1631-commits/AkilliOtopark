"""Projenin bütün ayarları burada. Deneme yaparken sadece bu dosyayı değiştir."""
import os

# Program nereden çalıştırılırsa çalıştırılsın proje klasörüne geçiyoruz.
# Böylece dosya yollarında Türkçe karakter (Masaüstü gibi) sorun çıkarmaz.
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 1) Görüntü hazırlama
BULANIKLIK = 5          # Gauss filtresi boyutu (tek sayı)
BLOK = 25               # Uyarlamalı eşikleme komşuluk boyutu (tek sayı)
SABIT = 10              # Eşikten çıkarılan sabit: büyürse daha az beyaz piksel kalır

# 2) Karar
DOLU_SINIRI = 0.03      # Park yerindeki beyaz piksel oranı bunu geçerse DOLU
KENAR_PAYI = 0.12       # Boyalı çizgiler sayılmasın diye her kenardan atılan pay
KARAR_KARESI = 12       # Durumun değişmesi için üst üste aynı çıkması gereken kare

# 3) Hareket (MOG2)
HAREKET_SINIRI = 0.02   # Park yerinin bu oranı hareketliyse karar bekletilir

# 4) Hizalama (ORB)
HIZALAMA_ARALIGI = 5    # Kaç karede bir kamera kayması kontrol edilsin

# 5) Araç tanıma (SSD)
GUVEN = 0.5             # Bu güvenin altındaki tahminler gösterilmez
