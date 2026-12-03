from django.contrib import admin
from .models import KullaniciProfili, Ekip, DestekTalebi, Ekipman, Rezervasyon


@admin.register(KullaniciProfili)
class KullaniciProfiliAdmin(admin.ModelAdmin):
    list_display = ('kullanici', 'rol')
    list_filter = ('rol',)


@admin.register(Ekip)
class EkipAdmin(admin.ModelAdmin):
    list_display = ('ad', 'aciklama')


@admin.register(DestekTalebi)
class DestekTalebiAdmin(admin.ModelAdmin):
    list_display = ('baslik', 'durum', 'atanan_ekip', 'olusturan', 'olusturulma_tarihi', 'cozulme_tarihi')
    list_filter = ('durum', 'atanan_ekip')
    search_fields = ('baslik', 'aciklama')


@admin.register(Ekipman)
class EkipmanAdmin(admin.ModelAdmin):
    list_display = ('ad', 'seri_no', 'aktif_mi')
    list_filter = ('aktif_mi',)

@admin.register(Rezervasyon)
class RezervasyonAdmin(admin.ModelAdmin):
    list_display = ('ekipman', 'kullanici', 'baslangic_zamani', 'bitis_zamani')
    