from django.core.management.base import BaseCommand
from django.core.files import File
from shop.models import Category, Painting
import requests
from io import BytesIO


class Command(BaseCommand):
    help = 'Загружает тестовые данные в базу'

    def handle(self, *args, **options):
        # Создаем категории
        categories_data = [
            {'name': 'Абстракция', 'slug': 'abstraction'},
            {'name': 'Реализм', 'slug': 'realism'},
            {'name': 'Импрессионизм', 'slug': 'impressionism'},
            {'name': 'Современное искусство', 'slug': 'modern-art'},
            {'name': 'Пейзажи', 'slug': 'landscapes'},
            {'name': 'Портреты', 'slug': 'portraits'},
        ]

        categories = {}
        for cat_data in categories_data:
            category, created = Category.objects.get_or_create(
                slug=cat_data['slug'],
                defaults={'name': cat_data['name']}
            )
            categories[cat_data['slug']] = category
            if created:
                self.stdout.write(self.style.SUCCESS(f'Создана категория: {category.name}'))

        # Данные картин
        paintings_data = [
            {
                'title': 'Звездная ночь',
                'slug': 'starry-night',
                'artist': 'Ван Гог',
                'category': 'impressionism',
                'style': 'impressionism',
                'technique': 'oil',
                'size': '60x80',
                'year': 1889,
                'price': 2500000,
                'description': 'Знаменитая картина Ван Гога, изображающая ночное небо над деревней. Одна из самых узнаваемых работ в истории искусства.',
                'stock': 1,
            },
            {
                'title': 'Абстрактная композиция',
                'slug': 'abstract-composition',
                'artist': 'Мария Иванова',
                'category': 'abstraction',
                'style': 'abstract',
                'technique': 'acrylic',
                'size': '50x70',
                'year': 2023,
                'price': 150000,
                'description': 'Современная абстрактная работа с яркими цветами и динамичной композицией.',
                'stock': 1,
            },
            {
                'title': 'Осенний лес',
                'slug': 'autumn-forest',
                'artist': 'Алексей Петров',
                'category': 'landscapes',
                'style': 'realism',
                'technique': 'oil',
                'size': '70x100',
                'year': 2022,
                'price': 320000,
                'description': 'Реалистичное изображение осеннего леса с богатой палитрой золотых и багряных оттенков.',
                'stock': 1,
            },
            {
                'title': 'Портрет женщины',
                'slug': 'portrait-woman',
                'artist': 'Елена Смирнова',
                'category': 'portraits',
                'style': 'realism',
                'technique': 'oil',
                'size': '40x50',
                'year': 2023,
                'price': 280000,
                'description': 'Женский портрет в реалистичной манере, передающий глубину и эмоциональность образа.',
                'stock': 1,
            },
            {
                'title': 'Городские огни',
                'slug': 'city-lights',
                'artist': 'Дмитрий Козлов',
                'category': 'modern-art',
                'style': 'modern',
                'technique': 'acrylic',
                'size': '60x80',
                'year': 2024,
                'price': 180000,
                'description': 'Современная интерпретация городского пейзажа в ярких неоновых тонах.',
                'stock': 1,
            },
            {
                'title': 'Морские волны',
                'slug': 'sea-waves',
                'artist': 'Ольга Морозова',
                'category': 'landscapes',
                'style': 'impressionism',
                'technique': 'watercolor',
                'size': '50x70',
                'year': 2023,
                'price': 95000,
                'description': 'Импрессионистическая работа, запечатлевшая движение морских волн в лучах закатного солнца.',
                'stock': 1,
            },
            {
                'title': 'Геометрические формы',
                'slug': 'geometric-shapes',
                'artist': 'Игорь Новиков',
                'category': 'abstraction',
                'style': 'abstract',
                'technique': 'acrylic',
                'size': '50x70',
                'year': 2024,
                'price': 120000,
                'description': 'Современная абстракция с геометрическими формами и контрастными цветами.',
                'stock': 1,
            },
            {
                'title': 'Старый мастер',
                'slug': 'old-master',
                'artist': 'Андрей Волков',
                'category': 'realism',
                'style': 'realism',
                'technique': 'oil',
                'size': '60x80',
                'year': 2022,
                'price': 450000,
                'description': 'Реалистичный портрет в классической технике масляной живописи.',
                'stock': 1,
            },
            {
                'title': 'Цветочная поляна',
                'slug': 'flower-meadow',
                'artist': 'Светлана Романова',
                'category': 'landscapes',
                'style': 'impressionism',
                'technique': 'pastel',
                'size': '40x50',
                'year': 2023,
                'price': 75000,
                'description': 'Нежная пастельная работа, изображающая цветущую поляну весной.',
                'stock': 1,
            },
            {
                'title': 'Урбан-арт',
                'slug': 'urban-art',
                'artist': 'Максим Соколов',
                'category': 'modern-art',
                'style': 'pop_art',
                'technique': 'mixed',
                'size': '70x100',
                'year': 2024,
                'price': 220000,
                'description': 'Поп-арт работа, вдохновленная городской культурой и современным искусством.',
                'stock': 1,
            },
            {
                'title': 'Тишина гор',
                'slug': 'mountain-silence',
                'artist': 'Владимир Лебедев',
                'category': 'landscapes',
                'style': 'realism',
                'technique': 'oil',
                'size': '80x120',
                'year': 2022,
                'price': 580000,
                'description': 'Величественный горный пейзаж, написанный в реалистичной манере с тонкой проработкой деталей.',
                'stock': 1,
            },
            {
                'title': 'Эмоции',
                'slug': 'emotions',
                'artist': 'Анна Кузнецова',
                'category': 'abstraction',
                'style': 'abstract',
                'technique': 'acrylic',
                'size': '50x70',
                'year': 2024,
                'price': 135000,
                'description': 'Абстрактная работа, передающая внутренние эмоции через цвет и форму.',
                'stock': 1,
            },
        ]

        for painting_data in paintings_data:
            category = categories[painting_data.pop('category')]
            painting, created = Painting.objects.get_or_create(
                slug=painting_data['slug'],
                defaults={
                    'category': category,
                    **painting_data
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Создана картина: {painting.title}'))

        # Загружаем изображения для картин
        self.stdout.write('\nЗагрузка изображений...')
        # Используем Picsum Photos - более быстрый и надежный источник
        image_urls = [
            'https://picsum.photos/id/1018/800/1000',
            'https://picsum.photos/id/1015/800/1000',
            'https://picsum.photos/id/1016/800/1000',
            'https://picsum.photos/id/1011/800/1000',
            'https://picsum.photos/id/1012/800/1000',
            'https://picsum.photos/id/1013/800/1000',
            'https://picsum.photos/id/1014/800/1000',
            'https://picsum.photos/id/1019/800/1000',
            'https://picsum.photos/id/1020/800/1000',
            'https://picsum.photos/id/1021/800/1000',
            'https://picsum.photos/id/1022/800/1000',
            'https://picsum.photos/id/1025/800/1000',
        ]
        
        all_paintings = Painting.objects.all()
        for index, painting in enumerate(all_paintings):
            try:
                if painting.image and painting.image.name:
                    continue
                image_url = image_urls[index % len(image_urls)]
                response = requests.get(image_url, timeout=30)
                response.raise_for_status()
                filename = f'{painting.slug}_{painting.id}.jpg'
                image_file = BytesIO(response.content)
                painting.image.save(filename, File(image_file), save=True)
                self.stdout.write(self.style.SUCCESS(f'Изображение загружено для "{painting.title}"'))
            except Exception as e:
                self.stdout.write(self.style.WARNING(f'Не удалось загрузить изображение для "{painting.title}": {str(e)}'))
        
        self.stdout.write(self.style.SUCCESS('\nТестовые данные успешно загружены с изображениями!'))

