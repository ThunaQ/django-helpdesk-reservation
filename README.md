# Eşzamanlı Destek Talebi ve Ekipman Rezervasyon Sistemi (Helpdesk & Equipment Reservation)

Kurumsal ekipler için **Rol Bazlı Yetkilendirme (RBAC)**, **SLA çözüm süresi takibi** ve **eşzamanlılık kontrolü (Concurrency Control)** sağlayan operasyon yönetim sistemi.

## Mimari ve Çözülen Mühendislik Problemleri

* **Servis Katmanı Mimarisi (`operasyon/services.py`):** Tüm iş kuralları ve yetki kontrolleri arayüzden ayrıştırılarak merkezi servis fonksiyonlarında toplandı.
* **Rol Bazlı Yetkilendirme (RBAC):** Kullanıcılar `YONETICI`, `TEKNISYEN` ve `CALISAN` rolleriyle sınırlandırıldı; yetkisiz talep atama veya durum değiştirme işlemleri `PermissionDenied` ile engellendi.
* **Durum Makinesi ve Otomatik SLA Kronometresi:** Destek talepleri `ACIK` ➔ `INCELENIYOR` ➔ `COZULDU` akışıyla yönetilir; talep çözüldüğü an `timezone.now()` ile mühürlenerek dakika bazında net çözüm süresi hesaplanır.
* **Eşzamanlı Rezervasyon Kilidi (`SELECT FOR UPDATE`):** Aynı ekipmana aynı zaman aralığı için milisaniye bazında eşzamanlı yapılan rezervasyon isteklerinde yarış durumunu (Race Condition) önlemek için `transaction.atomic()` bloğu içinde PostgreSQL satır kilitleme (`select_for_update()`) kullanıldı.

## Kurulum ve Çalıştırma

1. Sanal ortam oluşturun ve bağımlılıkları yükleyin:
   ```bash
   python -m venv venv
   pip install -r requirements.txt
   ```
2. `.env.example` dosyasını `.env` olarak kopyalayıp `SECRET_KEY` ve PostgreSQL şifrenizi girin.
3. PostgreSQL'de veritabanını oluşturduktan sonra tabloları kurun ve yönetici hesabı açın:
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```
4. Geliştirme sunucusunu başlatın:
   ```bash
   python manage.py runserver
   ```