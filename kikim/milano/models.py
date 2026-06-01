from django.contrib.auth.models import AbstractUser
from django.db import models


# ---------- Справочники ----------
class EdinicaIzmereniya(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Postavshik(models.Model):
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name


class Proizvoditel(models.Model):
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name


class PunktVydachi(models.Model):
    address = models.CharField(max_length=500)

    def __str__(self):
        return self.address


# ---------- Пользователь ----------
class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Администратор'),
        ('manager', 'Менеджер'),
        ('client', 'Авторизованный клиент'),
    ]
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)

    # Уникальные related_name для избежания конфликта
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='milano_user_groups',
        blank=True,
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='milano_user_permissions',
        blank=True,
    )

    def __str__(self):
        return f"{self.last_name} {self.first_name} ({self.get_role_display()})"


# ---------- Товар ----------
class Tovar(models.Model):
    artikul = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=200)  # прямое поле
    edinica = models.ForeignKey(EdinicaIzmereniya, on_delete=models.CASCADE)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    postavshik = models.ForeignKey(Postavshik, on_delete=models.CASCADE)
    proizvoditel = models.ForeignKey(Proizvoditel, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    discount = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    kolvo = models.IntegerField(default=0)
    description = models.TextField(blank=True)
    photo = models.CharField(max_length=200, blank=True)  # или ImageField после установки Pillow

    def __str__(self):
        return f"{self.artikul} - {self.name}"

    def itogovaya_cena(self):
        if self.discount:
            return float(self.price) * (1 - float(self.discount) / 100)
        return float(self.price)


class Zakaz(models.Model):
    STATUS_CHOICES = [
        (1, 'Новый'),
        (2, 'Завершен'),
    ]
    order_number = models.IntegerField(primary_key=True)
    order_date = models.DateField()
    delivery_date = models.DateField(null=True, blank=True)
    pickup_point = models.ForeignKey('PunktVydachi', on_delete=models.PROTECT)
    client = models.ForeignKey('User', on_delete=models.CASCADE)
    pickup_code = models.CharField(max_length=10)
    status = models.IntegerField(choices=STATUS_CHOICES)

class ZakazItem(models.Model):
    zakaz = models.ForeignKey(Zakaz, on_delete=models.CASCADE, related_name='items')
    artikul = models.ForeignKey('Tovar', on_delete=models.PROTECT, to_field='artikul')
    kolvo = models.IntegerField()