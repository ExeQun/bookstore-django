from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render

from .models import Author, Genre, Book


SORT_MAP = {
    'price_asc': 'price',
    'price_desc': '-price',
    'year': 'year_pub',
    'title': 'title',
}

PAGE_SIZE = 5


def seed_books():
    """Создаёт тестовые книги, если база пустая."""
    if Book.objects.exists():
        return

    authors_data = [
        ("Лев", "Толстой", "Россия"),
        ("Фёдор", "Достоевский", "Россия"),
        ("Джордж", "Оруэлл", "Великобритания"),
        ("Эрих", "Ремарк", "Германия"),
        ("Джоан", "Роулинг", "Великобритания"),
        ("Рэй", "Брэдбери", "США"),
    ]
    authors = [
        Author.objects.get_or_create(
            first_name=f, last_name=l, defaults={'country': c}
        )[0]
        for f, l, c in authors_data
    ]

    genres_data = [
        "Роман", "Фантастика", "Детектив",
        "Фэнтези", "Классика", "Антиутопия",
    ]
    genres = [
        Genre.objects.get_or_create(name=n)[0] for n in genres_data
    ]

    books_data = [
        ("Война и мир", 0, 4, "1200.00", 1869, True),
        ("Анна Каренина", 0, 0, "950.00", 1877, True),
        ("Преступление и наказание", 1, 4, "890.00", 1866, True),
        ("Идиот", 1, 0, "780.00", 1869, False),
        ("1984", 2, 5, "650.00", 1949, True),
        ("Скотный двор", 2, 5, "480.00", 1945, True),
        ("На западном фронте без перемен", 3, 0, "720.00", 1929, True),
        ("Три товарища", 3, 0, "690.00", 1936, False),
        ("Гарри Поттер и философский камень", 4, 3, "850.00", 1997, True),
        ("Гарри Поттер и Тайная комната", 4, 3, "830.00", 1998, True),
        ("451 градус по Фаренгейту", 5, 1, "560.00", 1953, True),
        ("Марсианские хроники", 5, 1, "610.00", 1950, False),
        ("Вино из одуванчиков", 5, 0, "540.00", 1957, True),
        ("Убийство в Восточном экспрессе", 4, 2, "620.00", 1934, True),
        ("Десять негритят", 4, 2, "590.00", 1939, True),
    ]
    for title, a_idx, g_idx, price, year, stock in books_data:
        Book.objects.create(
            title=title,
            author=authors[a_idx],
            genre=genres[g_idx],
            price=price,
            year_pub=year,
            in_stock=stock,
        )


def book_list(request):
    seed_books()  # <-- книги создаются здесь при первом заходе

    books = Book.objects.select_related('author', 'genre').all()
    genres = Genre.objects.all().order_by('name')

    # текстовый поиск
    q = request.GET.get('q', '').strip()
    if q:
        books = books.filter(
            Q(title__icontains=q)
            | Q(author__first_name__icontains=q)
            | Q(author__last_name__icontains=q)
        )

    # мультивыбор жанров
    genre_ids = [g for g in request.GET.getlist('genre') if g.isdigit()]
    if genre_ids:
        books = books.filter(genre_id__in=genre_ids)

    # год
    year = request.GET.get('year', '').strip()
    if year.isdigit():
        books = books.filter(year_pub=int(year))

    # диапазон цен
    price_min = request.GET.get('price_min', '').strip()
    price_max = request.GET.get('price_max', '').strip()
    if price_min:
        try:
            books = books.filter(price__gte=float(price_min))
        except ValueError:
            price_min = ''
    if price_max:
        try:
            books = books.filter(price__lte=float(price_max))
        except ValueError:
            price_max = ''

    # наличие
    in_stock = request.GET.get('in_stock', '')
    if in_stock:
        books = books.filter(in_stock=True)

    # сортировка
    sort = request.GET.get('sort', '').strip()
    if sort in SORT_MAP:
        books = books.order_by(SORT_MAP[sort])
    else:
        books = books.order_by('title')

    # пагинация
    paginator = Paginator(books, PAGE_SIZE)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    get_params = request.GET.copy()
    get_params.pop('page', None)
    querystring = get_params.urlencode()

    filters = {
        'q': q,
        'genres': genre_ids,
        'year': year if year.isdigit() else '',
        'price_min': price_min,
        'price_max': price_max,
        'in_stock': bool(in_stock),
        'sort': sort if sort in SORT_MAP else '',
    }

    context = {
        'page_obj': page_obj,
        'books': page_obj.object_list,
        'total_count': paginator.count,
        'genres': genres,
        'filters': filters,
        'querystring': querystring,
    }
    return render(request, 'books/book_list.html', context)