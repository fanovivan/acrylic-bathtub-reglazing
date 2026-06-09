from django.contrib import admin

from .models import AcrylicColor, BathtubSize, ReglazingPrice, Service, WorkExample


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "is_active", "order")
    list_editable = ("is_active", "order")
    list_filter = ("is_active",)
    search_fields = ("name", "description")
    ordering = ("order", "name")


@admin.register(BathtubSize)
class BathtubSizeAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "base_price", "order")
    list_editable = ("order",)
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "slug", "description")
    ordering = ("order", "name")


@admin.register(AcrylicColor)
class AcrylicColorAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "hex_code", "price_modifier", "order")
    list_editable = ("order",)
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "slug")
    ordering = ("order", "name")


@admin.register(ReglazingPrice)
class ReglazingPriceAdmin(admin.ModelAdmin):
    list_display = ("size", "color", "price")
    list_filter = ("size", "color")
    ordering = ("size__order", "color__order")
    autocomplete_fields = ("size", "color")


@admin.register(WorkExample)
class WorkExampleAdmin(admin.ModelAdmin):
    list_display = ("title", "size", "color", "is_active", "order")
    list_editable = ("is_active", "order")
    list_filter = ("is_active", "size", "color")
    search_fields = ("title", "description")
    ordering = ("order", "-id")
