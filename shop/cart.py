from decimal import Decimal
from django.conf import settings
from shop.models import Painting


class Cart:
    def __init__(self, request):
        """
        Инициализация корзины.
        """
        self.session = request.session
        cart = self.session.get('cart')
        if not cart:
            # Сохраняем пустую корзину в сессии
            cart = self.session['cart'] = {}
        self.cart = cart

    def add(self, painting, quantity=1, override_quantity=False):
        """
        Добавить картину в корзину или обновить её количество.
        """
        painting_id = str(painting.id)
        if painting_id not in self.cart:
            self.cart[painting_id] = {'quantity': 0, 'price': str(painting.price)}
        if override_quantity:
            self.cart[painting_id]['quantity'] = quantity
        else:
            self.cart[painting_id]['quantity'] += quantity
        self.save()

    def save(self):
        # Отмечаем сессию как "измененную", чтобы убедиться, что она сохранена
        self.session.modified = True

    def remove(self, painting):
        """
        Удалить картину из корзины.
        """
        painting_id = str(painting.id)
        if painting_id in self.cart:
            del self.cart[painting_id]
            self.save()

    def __iter__(self):
        """
        Проходим по товарам корзины и получаем соответствующие объекты Painting.
        """
        painting_ids = self.cart.keys()
        # Получаем объекты модели Painting и передаем их в корзину
        paintings = Painting.objects.filter(id__in=painting_ids)
        cart = self.cart.copy()
        for painting in paintings:
            cart[str(painting.id)]['painting'] = painting
        for item in cart.values():
            item['price'] = Decimal(item['price'])
            item['total_price'] = item['price'] * item['quantity']
            yield item

    def __len__(self):
        """
        Возвращает общее количество товаров в корзине.
        """
        return sum(item['quantity'] for item in self.cart.values())

    def get_total_price(self):
        """
        Возвращает общую стоимость корзины.
        """
        return sum(Decimal(item['price']) * item['quantity'] for item in self.cart.values())

    def clear(self):
        """
        Очистить корзину.
        """
        del self.session['cart']
        self.save()
