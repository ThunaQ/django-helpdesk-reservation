from django.db import transaction
from django.utils import timezone
from django.core.exceptions import PermissionDenied, ValidationError
from .models import DestekTalebi, Ekip, Ekipman, Rezervasyon

def _rol_getir(kullanici):
    """Kullanıcının profilindeki rol bilgisini güvenli şekilde okur."""
    if not hasattr(kullanici, 'profil'):
        raise PermissionDenied("Bu kullanıcıya atanmış bir rol profili bulunamadı.")
    return kullanici.profil.rol


def talep_durum_guncelle(kullanici, talep_id, yeni_durum):
    """
    Rol kontrolü yaparak destek talebinin durumunu günceller.
    Durum 'COZULDU' olduğunda SLA çözüm zamanını otomatik kaydeder.
    """
    rol = _rol_getir(kullanici)

    # 1. RBAC Kuralı: Standart çalışanlar talep durumunu değiştiremez
    if rol == 'CALISAN':
        raise PermissionDenied("Standart çalışanların talep durumunu değiştirme yetkisi yoktur.")

    talep = DestekTalebi.objects.get(id=talep_id)

    # 2. İş Akışı Kuralı: Kapanmış bir talebi yalnızca yönetici yeniden açabilir
    if talep.durum == 'COZULDU' and rol != 'YONETICI':
        raise ValidationError("Çözülmüş bir talebin durumu yalnızca yönetici tarafından değiştirilebilir.")

    talep.durum = yeni_durum

    # 3. SLA Kronometresi: Çözüldü anını mühürle
    if yeni_durum == 'COZULDU':
        talep.cozulme_tarihi = timezone.now()

    talep.save()
    return talep

def ekip_talep_ata(kullanici, talep_id, ekip_id):
    """
    Rol kontrolü yaparak destek talebini bir ekibe atar.
    """
    rol = _rol_getir(kullanici)

    # 1. RBAC Kuralı: Sadece yöneticiler talep atayabilir
    if rol != 'YONETICI':
        raise PermissionDenied("Sadece yöneticiler destek taleplerini atayabilir.")

    talep = DestekTalebi.objects.get(id=talep_id)
    ekip = Ekip.objects.get(id=ekip_id)

    talep.atanan_ekip = ekip
    talep.durum = 'INCELENIYOR'  # Talep atandığında durumunu güncelle
    talep.save()
    return talep

def rezervasyon_olustur(kullanici, ekipman_id, baslangic, bitis):
    """
    PostgreSQL satır kilitleme (SELECT FOR UPDATE) kullanarak
    eşzamanlı çakışmaları önler ve güvenli rezervasyon oluşturur.
    """
    # 1. Veritabanını kilitlemeden önce zaman aralığını doğrula
    if baslangic >= bitis:
        raise ValidationError("Bitiş zamanı başlangıç zamanından sonra olmalıdır.")

    with transaction.atomic():
        # PostgreSQL'de ilgili ekipman satırını işlem bitene kadar KİLİTLE
        ekipman = Ekipman.objects.select_for_update().get(id=ekipman_id)

        # 2. Ekipman aktif değilse işlemi durdur
        if not ekipman.aktif_mi:
            raise ValidationError("Bu ekipman şu anda rezervasyona kapalıdır.")

        # Çakışma Kontrolü: (MevcutBaslangic < YeniBitis) VE (MevcutBitis > YeniBaslangic)
        cakisma_var_mi = Rezervasyon.objects.filter(
            ekipman=ekipman,
            baslangic_zamani__lt=bitis,
            bitis_zamani__gt=baslangic
        ).exists()

        if cakisma_var_mi:
            raise ValidationError("Seçilen zaman aralığında bu ekipman zaten rezerve edilmiş.")

        return Rezervasyon.objects.create(
            ekipman=ekipman,
            kullanici=kullanici,
            baslangic_zamani=baslangic,
            bitis_zamani=bitis
        )