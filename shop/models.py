from django.db import models
from django.urls import reverse


class Category(models.Model):
    name = models.CharField(max_length=200, db_index=True, verbose_name='Название')
    slug = models.SlugField(max_length=200, unique=True, verbose_name='URL')

    class Meta:
        ordering = ('name',)
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('shop:painting_list_by_category', args=[self.slug])


class Painting(models.Model):
    STYLE_CHOICES = [
        ('abstract', 'Абстракция'),
        ('realism', 'Реализм'),
        ('impressionism', 'Импрессионизм'),
        ('modern', 'Современное искусство'),
        ('classic', 'Классика'),
        ('pop_art', 'Поп-арт'),
        ('landscape', 'Пейзаж'),
        ('portrait', 'Портрет'),
        ('still_life', 'Натюрморт'),
    ]
    
    TECHNIQUE_CHOICES = [
        ('oil', 'Масло'),
        ('watercolor', 'Акварель'),
        ('acrylic', 'Акрил'),
        ('graphics', 'Графика'),
        ('pastel', 'Пастель'),
        ('mixed', 'Смешанная техника'),
    ]
    
    SIZE_CHOICES = [
        ('30x40', '30x40 см'),
        ('40x50', '40x50 см'),
        ('50x70', '50x70 см'),
        ('60x80', '60x80 см'),
        ('70x100', '70x100 см'),
        ('80x120', '80x120 см'),
        ('100x150', '100x150 см'),
    ]

    category = models.ForeignKey(Category, related_name='paintings', on_delete=models.CASCADE, verbose_name='Категория')
    title = models.CharField(max_length=200, db_index=True, verbose_name='Название')
    slug = models.SlugField(max_length=200, db_index=True, verbose_name='URL')
    artist = models.CharField(max_length=200, verbose_name='Художник')
    image = models.ImageField(upload_to='paintings/%Y/%m/%d', blank=True, verbose_name='Изображение')
    description = models.TextField(blank=True, verbose_name='Описание')
    style = models.CharField(max_length=20, choices=STYLE_CHOICES, default='abstract', verbose_name='Стиль')
    technique = models.CharField(max_length=20, choices=TECHNIQUE_CHOICES, default='oil', verbose_name='Техника')
    size = models.CharField(max_length=20, choices=SIZE_CHOICES, default='50x70', verbose_name='Размер')
    year = models.PositiveIntegerField(verbose_name='Год создания', null=True, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Цена')
    stock = models.PositiveIntegerField(default=1, verbose_name='В наличии')
    available = models.BooleanField(default=True, verbose_name='Доступно')
    created = models.DateTimeField(auto_now_add=True, verbose_name='Создано')
    updated = models.DateTimeField(auto_now=True, verbose_name='Обновлено')

    class Meta:
        ordering = ('-created',)
        indexes = [
            models.Index(fields=['id', 'slug']),
            models.Index(fields=['style', 'technique']),
        ]
        verbose_name = 'Картина'
        verbose_name_plural = 'Картины'

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('shop:painting_detail', args=[self.id, self.slug])
    
    @property
    def get_image_url(self):
        """Возвращает URL изображения или случайное изображение из интернета"""
        if self.image:
            try:
                if hasattr(self.image, 'url') and self.image.url:
                    return self.image.url
            except:
                pass
        
        # Если локального изображения нет, используем случайное из интернета
        seed = self.id if self.id else abs(hash(self.title)) % 1000000
        return f'https://picsum.photos/seed/{seed}/600/800'


class Order(models.Model):
    STATUS_CHOICES = [
        ('new', 'Новый'),
        ('processing', 'В обработке'),
        ('completed', 'Выполнен'),
        ('cancelled', 'Отменен'),
    ]

    painting = models.ForeignKey(Painting, related_name='orders', on_delete=models.CASCADE, verbose_name='Картина')
    customer_name = models.CharField(max_length=100, verbose_name='Имя клиента')
    customer_email = models.EmailField(verbose_name='Email')
    customer_phone = models.CharField(max_length=20, verbose_name='Телефон')
    size = models.CharField(max_length=20, choices=Painting.SIZE_CHOICES, verbose_name='Размер', null=True, blank=True)
    quantity = models.PositiveIntegerField(default=1, verbose_name='Количество')
    comment = models.TextField(blank=True, verbose_name='Комментарий к заказу')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new', verbose_name='Статус')
    created = models.DateTimeField(auto_now_add=True, verbose_name='Создан')
    updated = models.DateTimeField(auto_now=True, verbose_name='Обновлен')

    class Meta:
        ordering = ('-created',)
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'

    def __str__(self):
        return f'Заказ #{self.id} - {self.painting.title}'

    def get_total_price(self):
        return self.painting.price * self.quantity

