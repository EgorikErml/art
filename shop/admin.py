from django.contrib import admin
from .models import Category, Painting, Order


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Painting)
class PaintingAdmin(admin.ModelAdmin):
    list_display = ['title', 'artist', 'style', 'technique', 'size', 'price', 'stock', 'available', 'created']
    list_filter = ['available', 'style', 'technique', 'category', 'created', 'updated']
    list_editable = ['price', 'stock', 'available']
    prepopulated_fields = {'slug': ('title',)}
    search_fields = ['title', 'artist', 'description']
    fieldsets = (
        ('Основная информация', {
            'fields': ('category', 'title', 'slug', 'artist', 'image', 'description')
        }),
        ('Характеристики', {
            'fields': ('style', 'technique', 'size', 'year')
        }),
        ('Продажа', {
            'fields': ('price', 'stock', 'available')
        }),
    )


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'painting', 'customer_name', 'customer_email', 'quantity', 'status', 'created']
    list_filter = ['status', 'created']
    list_editable = ['status']
    search_fields = ['customer_name', 'customer_email', 'customer_phone', 'painting__title']
    readonly_fields = ['created', 'updated']
    fieldsets = (
        ('Заказ', {
            'fields': ('painting', 'quantity', 'size')
        }),
        ('Данные клиента', {
            'fields': ('customer_name', 'customer_email', 'customer_phone', 'comment')
        }),
        ('Статус', {
            'fields': ('status', 'created', 'updated')
        }),
    )

