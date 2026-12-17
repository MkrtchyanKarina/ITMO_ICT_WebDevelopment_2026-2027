from datetime import date

from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Count, Max, Min

from ...models import Car, CarOwner, DriverLicense, Ownership


def seed():
    cars = []
    for i, (brand, model, color) in enumerate([
        ('Toyota', 'Corolla', 'красный'), ('Toyota', 'Camry', 'белый'),
        ('Kia', 'Rio', 'красный'), ('Lada', 'Vesta', 'серый'),
        ('Kia', 'Ceed', 'синий'), ('Skoda', 'Octavia', 'чёрный'),
    ], 1):
        car, _ = Car.objects.get_or_create(plate=f'DEMO-{i}', defaults=dict(brand=brand, model=model, color=color))
        cars.append(car)

    owners = []
    for i, (first, last, periods) in enumerate([
        ('Олег', 'Иванов', [(0, 2010, 2013), (2, 2014, 2016), (3, 2017, 2019)]),
        ('Анна', 'Петрова', [(0, 2019, None), (1, 2020, None), (3, 2021, None)]),
        ('Олег', 'Смирнов', [(2, 2018, None)]),
        ('Мария', 'Орлова', [(4, 2021, 2023)]),
        ('Иван', 'Соколов', [(5, 2022, None)]),
        ('Елена', 'Волкова', [(4, 2024, None)]),
    ], 1):
        number = f'DEMO{i:06d}'
        license = DriverLicense.objects.filter(number=number).select_related('owner').first()
        if license is None:
            owner = CarOwner.objects.create(first_name=first, last_name=last)
            DriverLicense.objects.create(owner=owner, number=number, category='B', issued_at=date(2000 + i, 5, 1))
        else:
            owner = license.owner
        owners.append(owner)
        for car_index, start, end in periods:
            Ownership.objects.get_or_create(owner=owner, car=cars[car_index], start_date=date(start, 1, 1), defaults={
                'end_date': date(end, 1, 1) if end else None,
            })
    return [owner.pk for owner in owners], [car.pk for car in cars]


class Command(BaseCommand):
    help = 'Создаёт демо-данные и выполняет запросы практики 3.1.'

    @transaction.atomic
    def handle(self, *args, **options):
        owner_ids, car_ids = seed()
        owners = CarOwner.objects.filter(pk__in=owner_ids)
        cars = Car.objects.filter(pk__in=car_ids)
        licenses = DriverLicense.objects.filter(owner__in=owners)
        ownerships = Ownership.objects.filter(owner__in=owners, car__in=cars)

        self.stdout.write('1. Созданные владельцы, удостоверения и машины:')
        for owner in owners.order_by('pk').prefetch_related('licenses', 'cars'):
            self.stdout.write(f'{owner}: {", ".join(str(card) for card in owner.licenses.all())}; '
                              f'{", ".join(str(car) for car in owner.cars.all())}')

        def show(label, result):
            self.stdout.write(f'{label}: {result}')

        self.stdout.write('\n2. Фильтрация:')
        show('Toyota', [str(car) for car in cars.filter(brand='Toyota').order_by('plate')])
        show('Водители по имени Олег', [str(owner) for owner in owners.filter(first_name='Олег').order_by('pk')])
        owner_id = owners.order_by('?').values_list('pk', flat=True).first()
        license = licenses.get(owner_id=owner_id, number__startswith='DEMO')
        show(f'Удостоверение случайного владельца ID={owner_id}', license)
        show('Владельцы красных машин', [str(owner) for owner in owners.filter(cars__color='красный', cars__in=cars).distinct().order_by('pk')])
        show('Начали владеть в 2010 году', [str(owner) for owner in owners.filter(ownerships__start_date__year=2010, ownerships__car__in=cars).distinct().order_by('pk')])

        self.stdout.write('\n3. Агрегация, группировка и сортировка:')
        show('Самое раннее удостоверение', licenses.aggregate(earliest=Min('issued_at'))['earliest'])
        show('Последнее начало владения Corolla', ownerships.filter(car__model='Corolla').aggregate(latest=Max('start_date'))['latest'])
        show('Число машин по владельцам', [(str(owner), owner.car_count) for owner in owners.annotate(car_count=Count('cars', distinct=True)).order_by('pk')])
        show('Число машин по маркам', list(cars.values('brand').annotate(car_count=Count('pk')).order_by('brand').values_list('brand', 'car_count')))
        show('Владельцы по дате выдачи', [(str(owner), str(owner.first_issued)) for owner in owners.annotate(first_issued=Min('licenses__issued_at')).order_by('first_issued', 'pk').distinct()])
