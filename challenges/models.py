import typing

from django.db import models
from django.utils import timezone


class Book(models.Model):
    title = models.CharField(max_length=256)
    author_full_name = models.CharField(max_length=256)
    isbn = models.CharField(max_length=10)

    def __str__(self):
        return self.title


class Laptop(models.Model):

    class Meta:
        verbose_name = 'laptop'
        verbose_name_plural = 'laptops'
        ordering = ["-added_at"]

    BrandChoices = [
        ('APL', 'Apple'),
        ('LEN', 'Lenovo'),
        ('DEL', 'Dell'),
    ]

    brand = models.CharField(max_length=3, choices=BrandChoices)
    year = models.PositiveSmallIntegerField()
    ram = models.PositiveSmallIntegerField()
    hdd = models.PositiveSmallIntegerField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField()
    added_at = models.DateField(auto_now_add=True)

    def __str__(self) -> str:
        return f'{self.brand} {self.year}'

    def to_json(self) -> dict[str, typing.Any]:
        return {
            'id': self.pk,
            'brand': self.brand,
            'year': self.year,
            'ram': self.ram,
            'hdd': self.hdd,
            'price': self.price,
            'stock': self.stock,
            'added_at': self.added_at,
        }


class Post(models.Model):

    class Meta:
        verbose_name = 'post'
        verbose_name_plural = 'posts'
        ordering = ["-created_at"]

    StateChoices = [
        ('published', 'Oпубликован'),
        ('un_published', 'Не опубликован'),
        ('banned', 'Забанен'),
    ]

    CategoryChoices = [
        ('personal', 'Личное'),
        ('travel', 'Путешествия'),
    ]

    name = models.CharField(max_length=256)
    text = models.CharField(max_length=2048)
    autor = models.CharField(max_length=128)
    state = models.CharField(max_length=12, choices=StateChoices, default='un_published')
    category = models.CharField(max_length=12, choices=CategoryChoices, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    published_at = models.DateTimeField(null=True, blank=True)

    def __str__(self) -> str:
        return f'{self.name} {self.autor}'

    def to_json(self) -> dict[str, typing.Any]:
        return {
            'id': self.pk,
            'name': self.name,
            'text': self.text,
            'autor': self.autor,
            'state': self.state,
            'category': self.category,
            'created_at': self.created_at,
            'published_at': self.published_at,
        }

    def save(self, *args, **kwargs):
        if self.state == 'published' and not self.published_at:
            self.published_at = timezone.now()
        super().save(*args, **kwargs)
