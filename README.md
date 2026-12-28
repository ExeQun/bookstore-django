# 📚 Читай-Город — каталог книг

Учебный Django-проект: главная страница интернет-магазина книг с многофакторным поиском, фильтрацией, сортировкой и пагинацией.

## Стек

- Python 3.10+
- Django 4.2+
- SQLite

## Функциональность

- Поиск по названию и автору (Q-объекты, `icontains`)
- Фильтр по жанру (мультивыбор + пункт «Все жанры»)
- Фильтр по году издания
- Диапазон цен «от» и «до» с валидацией
- Фильтр «Только в наличии»
- Сортировка: цена ↑/↓, год, название
- Пагинация по 5 книг с сохранением фильтров
- Сохранение выбранных значений в форме
- Сообщение при пустом результате
- Кнопка «Сбросить фильтры»
- Автосоздание тестовых данных при первом заходе

## Структура проекта
bookstore_project/
├── .gitignore
├── manage.py
├── README.md
├── bookstore/
│ ├── settings.py
│ ├── urls.py
│ └── wsgi.py
├── books/
│ ├── admin.py
│ ├── models.py
│ ├── urls.py
│ └── views.py
└── templates/
└── books/
└── book_list.html

text

## Модели

### `Author`
- `first_name` — имя
- `last_name` — фамилия
- `country` — страна (необязательно)

### `Genre`
- `name` — название жанра (уникальное)

### `Book`
- `title` — название
- `author` — FK на `Author`
- `genre` — FK на `Genre` (SET_NULL)
- `price` — цена (Decimal)
- `year_pub` — год издания
- `in_stock` — наличие

## Функции и методы

### `books/views.py`

#### `seed_books()`
Создаёт тестовые данные (6 авторов, 6 жанров, 15 книг), если база пустая. Вызывается при каждом заходе на главную; если книги уже есть — ничего не делает.

#### `book_list(request)`
Основное представление главной страницы. Принимает GET-параметры, применяет фильтры, сортировку и пагинацию, возвращает отрендеренный шаблон.

Шаги внутри функции:
1. `seed_books()` — гарантирует наличие данных.
2. `Book.objects.select_related('author', 'genre').all()` — базовая выборка с JOIN.
3. Текстовый поиск `q` через `Q(title__icontains=...) | Q(author__first_name__icontains=...) | Q(author__last_name__icontains=...)`.
4. Мультивыбор жанров: `request.GET.getlist('genre')`, фильтр `genre_id__in`.
5. Фильтр по году `year_pub`.
6. Диапазон цен `price__gte` / `price__lte` с `try/except ValueError`.
7. Фильтр `in_stock=True`.
8. Сортировка по `SORT_MAP`.
9. Пагинация `Paginator(books, 5)`, `get_page`.
10. Формирование `querystring` без `page` для ссылок пагинации.
11. Сборка `filters` для сохранения значений в форме.
12. `render` шаблона `books/book_list.html`.

### `books/models.py`

#### `Author.__str__()`
Возвращает `"Имя Фамилия"`.

#### `Genre.__str__()`
Возвращает название жанра.

#### `Book.__str__()`
Возвращает название книги.

### `books/admin.py`

#### `AuthorAdmin`
Настройки отображения авторов в админке: `list_display`, `search_fields`.

#### `GenreAdmin`
Настройки отображения жанров.

#### `BookAdmin`
Настройки отображения книг: `list_display`, `list_filter`, `search_fields`.

## Шаблон

### `templates/books/book_list.html`
- Форма `method="get" action="/"`.
- Поля: `q`, `genre` (multiple), `year`, `price_min`, `price_max`, `sort`, `in_stock`.
- Таблица результатов: название, автор, жанр, цена, год, наличие.
- Счётчик «Найдено: N книг».
- Блок пагинации с сохранением фильтров через `querystring`.
- Сообщение «По вашему запросу ничего не найдено» при пустом результате.

## Запуск

```bash
pip install django
python manage.py migrate
python manage.py runserver
