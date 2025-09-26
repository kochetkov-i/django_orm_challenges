"""
В этом задании вам предстоит работать с моделью поста в блоге. У него есть название, текст, имя автора, статус
(опубликован/не опубликован/забанен), дата создания, дата публикации, категория (одна из нескольких вариантов).

Ваша задача:
- создать соответствующую модель (в models.py)
- создать и применить миграцию по созданию модели (миграцию нужно добавить в пул-реквест)
- заполнить вашу локальную базу несколькими ноутбуками для облегчения тестирования
- реализовать у модели метод to_json, который будет преобразовывать объект книги в json-сериализуемый словарь
- по очереди реализовать каждую из вьюх в этом файле, проверяя правильность их работу в браузере
"""
import datetime

from django.db.models import Q, QuerySet
from django.http import HttpRequest, HttpResponse, HttpResponseNotAllowed, JsonResponse, HttpResponseBadRequest

from challenges.models import Post


def get_post_list(filter_value: Q) -> QuerySet[Post]:
    return Post.objects.filter(filter_value)


def last_posts_list_view(request: HttpRequest) -> HttpResponse:
    """
    В этой вьюхе вам нужно вернуть 3 последних опубликованных поста.
    """
    posts_list = get_post_list(Q(state='published'))
    last_published = posts_list.order_by('-published_at')[:3]

    return JsonResponse([post.to_json() for post in last_published], safe=False)


def posts_search_view(request: HttpRequest) -> HttpResponse:
    """
    В этой вьюхе вам нужно вернуть все посты, которые подходят под поисковый запрос.
    Сам запрос возьмите из get-параметра query.
    Подходящесть поста можете определять по вхождению запроса в название или текст поста, например.
    """
    if not request.method == 'GET':
        return HttpResponseNotAllowed(permitted_methods=['GET'])

    query = request.GET.get('query')
    if not query:
        return HttpResponseBadRequest()

    posts_search_list = get_post_list(Q(text__icontains=query)|Q(name__icontains=query))

    return JsonResponse([post.to_json() for post in posts_search_list], safe=False)


def untagged_posts_list_view(request: HttpRequest) -> HttpResponse:
    """
    В этой вьюхе вам нужно вернуть все посты без категории, отсортируйте их по автору и дате создания.
    """
    untagged_posts_list = get_post_list(Q(category__isnull=True))
    sorted_untagged_posts_list = untagged_posts_list.order_by('autor', '-created_at')

    return JsonResponse([post.to_json() for post in sorted_untagged_posts_list], safe=False)


def categories_posts_list_view(request: HttpRequest) -> HttpResponse:
    """
    В этой вьюхе вам нужно вернуть все посты все посты, категория которых принадлежит одной из указанных.
    Возьмите get-параметр categories, в нём разделённый запятой список выбранных категорий.
    """
    if not request.method == 'GET':
        return HttpResponseNotAllowed(permitted_methods=['GET'])

    categories = request.GET.get('categories')
    if not categories:
        return HttpResponseBadRequest()

    categories = categories.split(',')
    categories_posts_list = get_post_list(Q(category__in=categories))

    return JsonResponse([post.to_json() for post in categories_posts_list], safe=False)


def last_days_posts_list_view(request: HttpRequest) -> HttpResponse:
    """
    В этой вьюхе вам нужно вернуть посты, опубликованные за последние last_days дней.
    Значение last_days возьмите из соответствующего get-параметра.
    """
    if not request.method == 'GET':
        return HttpResponseNotAllowed(permitted_methods=['GET'])

    last_days = request.GET.get('last_days')
    if not last_days or int(last_days)< 0:
        return HttpResponseBadRequest()

    last_days = int(last_days)
    search_date = datetime.datetime.now() - datetime.timedelta(days=last_days)
    posts_search_list = get_post_list(Q(published_at__gte=search_date))

    return JsonResponse([post.to_json() for post in posts_search_list], safe=False)
