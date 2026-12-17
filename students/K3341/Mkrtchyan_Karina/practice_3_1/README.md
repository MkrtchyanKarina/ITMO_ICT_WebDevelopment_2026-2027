# Практика 3.1 — запросы Django ORM

Отдельный проект на основе [практики 2.1](https://rendex85.github.io/ITMO_ICT_WebDevelopment_Docs/lab2/practice1/). База `db.sqlite3` создаётся в этой папке при миграции; PostgreSQL и проект библиотеки не используются.

Из папки `practice_3_1`:

```powershell
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py practice_queries
```

Команда создаёт вымышленные данные и печатает результаты всех запросов. Повторный запуск на неизменённом демо-наборе не дублирует записи. Файл базы не нужно включать в Git: для воспроизведения достаточно миграций и команды.

Для просмотра страницы владельца запустите `python manage.py runserver 8002` и откройте `http://127.0.0.1:8002/owner/1/` (на свежей базе после заполнения). Для доступа к `http://127.0.0.1:8002/admin/` предварительно создайте отдельного суперпользователя командой `python manage.py createsuperuser`. Все четыре модели зарегистрированы в админке.

## Отчёт по практике 3.1

Полный код: [practice_queries.py](project_first_app/management/commands/practice_queries.py). Ниже — результаты запуска на чистой базе.

### 1. Создание записей и связей

`Car.objects.get_or_create(...)` подготавливает автомобили, `CarOwner.objects.create(...)` и `DriverLicense.objects.create(...)` создают владельцев и их удостоверения. `Ownership.objects.get_or_create(owner=owner, car=car, start_date=..., defaults={'end_date': ...})` создаёт связь с датами владения.

| Владелец | Удостоверение | Машины |
| --- | --- | --- |
| Олег Иванов | DEMO000001 | Corolla, Rio, Vesta |
| Анна Петрова | DEMO000002 | Corolla, Camry, Vesta |
| Олег Смирнов | DEMO000003 | Rio |
| Мария Орлова | DEMO000004 | Ceed |
| Иван Соколов | DEMO000005 | Octavia |
| Елена Волкова | DEMO000006 | Ceed |

Всего 6 владельцев, 6 машин, 6 удостоверений и 10 записей владения. Например, одну и ту же Corolla (`DEMO-1`) сначала имел Олег Иванов, потом Анна Петрова. `owner.cars.all()` возвращает автомобили, `car.owners.all()` — владельцев (`related_name='owners'`), а `owner.ownerships.all()` — строки промежуточной таблицы с датами (`related_name='ownerships'`).

### 2. Фильтрация

В примерах `cars`, `owners`, `licenses` и `ownerships` — выборки демо-данных из команды.

| Запрос | Результат |
| --- | --- |
| `cars.filter(brand='Toyota')` | Corolla, Camry |
| `owners.filter(first_name='Олег')` | Олег Иванов, Олег Смирнов |
| `owner_id = owners.order_by('?').values_list('pk', flat=True).first()`; `licenses.get(owner_id=owner_id, number__startswith='DEMO')` | Например, ID 6 → объект `DriverLicense` с номером `DEMO000006`; владелец выбирается случайно |
| `owners.filter(cars__color='красный', cars__in=cars).distinct()` | Олег Иванов, Анна Петрова, Олег Смирнов |
| `owners.filter(ownerships__start_date__year=2010, ownerships__car__in=cars).distinct()` | Олег Иванов |

`cars__color` проходит по M2M к полю машины. `ownerships__start_date__year` проходит по обратной связи к дате начала владения и фильтрует по году. `distinct()` убирает повторы владельца, если под условие подошли несколько связанных строк.

### 3. Агрегация, группировка и сортировка

| Запрос | Результат |
| --- | --- |
| `licenses.aggregate(earliest=Min('issued_at'))` | 2001-05-01 |
| `ownerships.filter(car__model='Corolla').aggregate(latest=Max('start_date'))` | 2019-01-01 — самая поздняя дата **начала** владения Corolla |
| `owners.annotate(car_count=Count('cars', distinct=True))` | 3, 3, 1, 1, 1, 1 в порядке таблицы владельцев |
| `cars.values('brand').annotate(car_count=Count('pk')).order_by('brand')` | Kia — 2, Lada — 1, Skoda — 1, Toyota — 2 |
| `owners.annotate(first_issued=Min('licenses__issued_at')).order_by('first_issued', 'pk').distinct()` | Олег Иванов → Анна Петрова → Олег Смирнов → Мария Орлова → Иван Соколов → Елена Волкова |

`aggregate()` возвращает общий итог, `annotate()` добавляет показатель каждой записи, а `values('brand')` перед `annotate()` задаёт группировку по марке.
