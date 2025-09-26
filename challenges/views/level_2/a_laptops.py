"""
В этом задании вам предстоит работать с моделью ноутбука. У него есть бренд (один из нескольких вариантов),
год выпуска, количество оперативной памяти, объём жесткого диска, цена, количество этих ноутбуков на складе
и дата добавления.

Ваша задача:
- создать соответствующую модель (в models.py)
- создать и применить миграцию по созданию модели (миграцию нужно добавить в пул-реквест)
- заполнить вашу локальную базу несколькими ноутбуками для облегчения тестирования
  (я бы советовал использовать для этого shell)
- реализовать у модели метод to_json, который будет преобразовывать объект ноутбука в json-сериализуемый словарь
- по очереди реализовать каждую из вьюх в этом файле, проверяя правильность их работу в браузере
"""
import decimal

from django.db.models import QuerySet, Q
from django.http import (HttpRequest, HttpResponse, JsonResponse, HttpResponseNotAllowed, HttpResponseForbidden,
                         HttpResponseNotFound)
from django.shortcuts import get_object_or_404

from challenges.models import Laptop


def laptop_details_view(request: HttpRequest, laptop_id: int) -> HttpResponse:
    """
    В этой вьюхе вам нужно вернуть json-описание ноутбука по его id.
    Если такого id нет, вернуть 404.
    """
    laptop = get_object_or_404(Laptop, pk=laptop_id)
    return JsonResponse(laptop.to_json())


def get_laptop_list(filter_value: Q) -> QuerySet[Laptop]:
    return Laptop.objects.filter(filter_value)


def laptop_in_stock_list_view(request: HttpRequest) -> HttpResponse:
    """
    В этой вьюхе вам нужно вернуть json-описание всех ноутбуков, которых на складе больше нуля.
    Отсортируйте ноутбуки по дате добавления, сначала самый новый.
    """
    laptop_in_stock_list = get_laptop_list(Q(stock__gt=0))
    return JsonResponse([laptop.to_json() for laptop in laptop_in_stock_list], safe=False)


def laptop_filter_view(request: HttpRequest) -> HttpResponse:
    """
    В этой вьюхе вам нужно вернуть список ноутбуков с указанным брендом и указанной минимальной ценой.
    Бренд и цену возьмите из get-параметров с названиями brand и min_price.
    Если бренд не входит в список доступных у вас на сайте или если цена отрицательная, верните 403.
    Отсортируйте ноутбуки по цене, сначала самый дешевый.
    """
    if not request.method == 'GET':
        return HttpResponseNotAllowed(permitted_methods=['GET'])

    allowed_brand_list = [code for code, label in Laptop.BrandChoices]
    brand = request.GET.get('brand')
    min_price = decimal.Decimal(request.GET.get('min_price'))

    if not(brand in allowed_brand_list) or min_price < 0:
        return HttpResponseForbidden()

    laptop_filter_list = get_laptop_list(Q(brand=brand, price__gte=min_price))
    ordered_laptop_filter_list = laptop_filter_list.order_by('price')

    return JsonResponse([laptop.to_json() for laptop in ordered_laptop_filter_list], safe=False)


def last_laptop_details_view(request: HttpRequest) -> HttpResponse:
    """
    В этой вьюхе вам нужно вернуть json-описание последнего созданного ноутбука.
    Если ноутбуков нет вообще, вернуть 404.
    """
    laptop_filter_list = get_laptop_list(Q())
    last_laptop_list = laptop_filter_list.first()
    if not last_laptop_list:
        return HttpResponseNotFound()
    return JsonResponse(last_laptop_list.to_json())
