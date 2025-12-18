from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.db.models import Q
from .models import Category, Painting, Order
from .cart import Cart
from .forms import CartAddPaintingForm, OrderForm


def painting_list(request, category_slug=None):
    category = None
    categories = Category.objects.all()
    paintings = Painting.objects.filter(available=True)
    
    # Фильтрация по категории
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        paintings = paintings.filter(category=category)
    
    # Фильтрация по стилю
    style_filter = request.GET.get('style')
    if style_filter:
        paintings = paintings.filter(style=style_filter)
    
    # Фильтрация по технике
    technique_filter = request.GET.get('technique')
    if technique_filter:
        paintings = paintings.filter(technique=technique_filter)
    
    # Поиск
    search_query = request.GET.get('search')
    if search_query:
        paintings = paintings.filter(
            Q(title__icontains=search_query) |
            Q(artist__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    # Получаем уникальные стили и техники для фильтров
    styles = Painting.objects.filter(available=True).values_list('style', flat=True).distinct()
    techniques = Painting.objects.filter(available=True).values_list('technique', flat=True).distinct()
    
    return render(request, 'shop/painting/list.html', {
        'category': category,
        'categories': categories,
        'paintings': paintings,
        'styles': Painting.STYLE_CHOICES,
        'techniques': Painting.TECHNIQUE_CHOICES,
        'selected_style': style_filter,
        'selected_technique': technique_filter,
        'search_query': search_query,
    })


def painting_detail(request, id, slug):
    painting = get_object_or_404(Painting, id=id, slug=slug, available=True)
    cart_painting_form = CartAddPaintingForm()
    
    if request.method == 'POST':
        order_form = OrderForm(request.POST)
        if order_form.is_valid():
            order = order_form.save(commit=False)
            order.painting = painting
            order.save()
            messages.success(request, 'Ваш заказ успешно оформлен! Мы свяжемся с вами в ближайшее время.')
            return redirect('shop:order_success', order_id=order.id)
    else:
        order_form = OrderForm(initial={'size': painting.size})
    
    return render(request, 'shop/painting/detail.html', {
        'painting': painting,
        'cart_painting_form': cart_painting_form,
        'order_form': order_form,
    })


@require_POST
def cart_add(request, painting_id):
    cart = Cart(request)
    painting = get_object_or_404(Painting, id=painting_id)
    form = CartAddPaintingForm(request.POST)
    if form.is_valid():
        cd = form.cleaned_data
        cart.add(painting=painting, quantity=cd['quantity'], override_quantity=cd['override'])
        messages.success(request, f'Картина "{painting.title}" добавлена в корзину')
    return redirect('shop:painting_detail', id=painting.id, slug=painting.slug)


def cart_remove(request, painting_id):
    cart = Cart(request)
    painting = get_object_or_404(Painting, id=painting_id)
    cart.remove(painting)
    messages.success(request, f'Картина "{painting.title}" удалена из корзины')
    return redirect('shop:cart_detail')


def cart_detail(request):
    cart = Cart(request)
    for item in cart:
        item['update_quantity_form'] = CartAddPaintingForm(initial={'quantity': item['quantity'], 'override': True})
    return render(request, 'shop/cart/detail.html', {'cart': cart})


def order_create(request):
    cart = Cart(request)
    if request.method == 'POST':
        order_form = OrderForm(request.POST)
        if order_form.is_valid():
            # Здесь можно создать заказы для каждой картины в корзине
            # Для простоты создаем один заказ на первую картину
            if cart:
                first_item = next(iter(cart))
                painting = first_item['painting']
                order = order_form.save(commit=False)
                order.painting = painting
                order.quantity = first_item['quantity']
                order.save()
                cart.clear()
                messages.success(request, 'Ваш заказ успешно оформлен!')
                return redirect('shop:order_success', order_id=order.id)
    else:
        order_form = OrderForm()
    return render(request, 'shop/order/create.html', {'cart': cart, 'order_form': order_form})


def order_success(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'shop/order/success.html', {'order': order})


def orders_list(request):
    # Только для администраторов (можно добавить проверку прав)
    orders = Order.objects.all()
    return render(request, 'shop/order/list.html', {'orders': orders})

