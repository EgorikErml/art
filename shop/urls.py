from django.urls import path
from . import views

app_name = 'shop'

urlpatterns = [
    path('', views.painting_list, name='painting_list'),
    path('category/<slug:category_slug>/', views.painting_list, name='painting_list_by_category'),
    path('painting/<int:id>/<slug:slug>/', views.painting_detail, name='painting_detail'),
    path('cart/add/<int:painting_id>/', views.cart_add, name='cart_add'),
    path('cart/remove/<int:painting_id>/', views.cart_remove, name='cart_remove'),
    path('cart/', views.cart_detail, name='cart_detail'),
    path('order/create/', views.order_create, name='order_create'),
    path('order/success/<int:order_id>/', views.order_success, name='order_success'),
    path('orders/', views.orders_list, name='orders_list'),
]

