from django.db import models

class Car(models.Model):
    plate = models.CharField(max_length=15, unique=True)
    brand = models.CharField(max_length=20)
    model = models.CharField(max_length=20)
    color = models.CharField(max_length=30, blank=True, null=True)

    def __str__(self):
        return f'{self.brand} {self.model} ({self.plate})'


class CarOwner(models.Model):
    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    birth_date = models.DateField(blank=True, null=True)
    cars = models.ManyToManyField(Car, through='Ownership', related_name='owners')

    def __str__(self):
        return f'{self.first_name} {self.last_name}'


class Ownership(models.Model):
    owner = models.ForeignKey(CarOwner, on_delete=models.CASCADE, related_name='ownerships')
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name='ownerships')
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['owner', 'car', 'start_date'], name='unique_ownership_start'),
            models.CheckConstraint(condition=models.Q(end_date__isnull=True) | models.Q(end_date__gt=models.F('start_date')), name='ownership_end_after_start'),
        ]


class DriverLicense(models.Model):
    class Category(models.TextChoices):
        A = 'A', 'Мотоциклы'
        B = 'B', 'Легковые автомобили'
        C = 'C', 'Грузовые автомобили'

    owner = models.ForeignKey(CarOwner, on_delete=models.CASCADE, related_name='licenses')
    number = models.CharField(max_length=10, unique=True)
    category = models.CharField(max_length=10, choices=Category.choices)
    issued_at = models.DateField()

    def __str__(self):
        return self.number
