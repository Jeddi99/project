from django.contrib import admin
from .models import Product, ProductListing, Brand, Category, ShopReport

@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ('name', 'logo_url')

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'icon_emoji')

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'product_brand', 'product_category', 'official_price')

@admin.register(ProductListing)
class ProductListingAdmin(admin.ModelAdmin):
        list_display = ('shop_name', 'product', 'platform', 'price', 'trust_score', 'is_scam_warning')
        list_filter = ('platform', 'is_scam_warning')
        search_fields = ('shop_name', 'product__name')

@admin.register(ShopReport)
class ShopReportAdmin(admin.ModelAdmin):
    list_display = ('listing', 'status', 'created_at')
    list_filter = ('status',)
