from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import render

from .models import Book, Genre


SORT_MAP = {
    'price_asc': 'price',
    'price_desc': '-price',
    'year': 'year_pub',
    'title': 'title',
}

PAGE_SIZE = 5


def book_list(request):
    books = Book.objects.select_related('author', 'genre').all()
    genres = Genre.objects.all().order_by('name')

    # --- текстовый поиск по названию и автору ---
    q = request.GET.get('q', '').strip()
    if q:
        books = books.filter(
            Q(title__icontains=q)
            | Q(author__first_name__icontains=q)
            | Q(author__last_name__icontains=q)
        )

    # --- мультивыбор жанров ---
    genre_ids = [g for g in request.GET.getlist('genre') if g.isdigit()]
    if genre_ids:
        books = books.filter(genre_id__in=genre_ids)

    # --- фильтр по году издания ---
    year = request.GET.get('year', '').strip()
    if year.isdigit():
        books = books.filter(year_pub=int(year))

    # --- диапазон цен от/до с проверкой ---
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

    # --- фильтр по наличию ---
    in_stock = request.GET.get('in_stock', '')
    if in_stock:
        books = books.filter(in_stock=True)

    # --- сортировка ---
    sort = request.GET.get('sort', '').strip()
    if sort in SORT_MAP:
        books = books.order_by(SORT_MAP[sort])
    else:
        books = books.order_by('title')

    # --- пагинация с сохранением фильтров ---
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