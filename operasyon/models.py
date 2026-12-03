from django.db import models
from django.contrib.auth.models import User


# 1. Rol Bazlı Yetkilendirme (RBAC) için Kullanıcı Profili
class KullaniciProfili(models.Model):
    ROL_SECENEKLERI = [
        ('CALISAN', 'Standart Çalışan'),
        ('TEKNISYEN', 'Destek Teknisyeni'),
        ('YONETICI', 'Sistem Yöneticisi'),
    ]
    kullanici = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profil')
    rol = models.CharField(max_length=20, choices=ROL_SECENEKLERI, default='CALISAN')

    def __str__(self):
        return f"{self.kullanici.username} ({self.get_rol_display()})"


# 2. Destek Ekipleri (Ağ, Yazılım, Donanım vb.)
class Ekip(models.Model):
    ad = models.CharField(max_length=100, unique=True)
    aciklama = models.TextField(blank=True)

    def __str__(self):
        return self.ad


# 3. Destek Talepleri ve Çözüm Süresi (SLA) Takibi
class DestekTalebi(models.Model):
    DURUM_SECENEKLERI = [
        ('ACIK', 'Açık'),
        ('INCELENIYOR', 'İnceleniyor'),
        ('COZULDU', 'Çözüldü'),
    ]
    baslik = models.CharField(max_length=150)
    aciklama = models.TextField()
    durum = models.CharField(max_length=20, choices=DURUM_SECENEKLERI, default='ACIK')
    olusturan = models.ForeignKey(User, on_delete=models.CASCADE, related_name='actigi_talepler')
    atanan_ekip = models.ForeignKey(Ekip, on_delete=models.SET_NULL, null=True, blank=True, related_name='talepler')
    olusturulma_tarihi = models.DateTimeField(auto_now_add=True)
    cozulme_tarihi = models.DateTimeField(null=True, blank=True)

    def cozum_suresi_dakika(self):
        if self.cozulme_tarihi and self.olusturulma_tarihi:
            fark = self.cozulme_tarihi - self.olusturulma_tarihi
            return round(fark.total_seconds() / 60, 1)
        return None

    def __str__(self):
        return f"[{self.get_durum_display()}] {self.baslik}"


# 4. Ortak Kullanım Ekipmanları
class Ekipman(models.Model):
    ad = models.CharField(max_length=100)
    seri_no = models.CharField(max_length=50, unique=True)
    aktif_mi = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.ad} ({self.seri_no})"

class Rezervasyon(models.Model):
    ekipman = models.ForeignKey(Ekipman, on_delete=models.CASCADE, related_name='rezervasyonlar')
    kullanici = models.ForeignKey(User, on_delete=models.CASCADE, related_name='rezervasyonlar')
    baslangic_zamani = models.DateTimeField()
    bitis_zamani = models.DateTimeField()
    olusturulma_tarihi = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.kullanici.username} - {self.ekipman.ad} ({self.baslangic_zamani} - {self.bitis_zamani})"

# Create your models here.
