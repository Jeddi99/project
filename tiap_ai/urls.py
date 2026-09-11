from django.contrib import admin
from django.urls import path
# pyrefly: ignore [missing-import]
from products import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.dashboard, name='dashboard'),
    path('login/', views.login_view, name='login'),
    path('product/add/', views.add_product, name='add_product'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
    path('product/demo/', views.product_detail, name='product_demo'),
    path('flash-sale/', views.flash_sale, name='flash_sale'),
    path('brands/', views.brands, name='brands'),
    path('categories/', views.categories, name='categories'),
    path('favorites/', views.favorites, name='favorites'),
    path('toggle-favorite/<int:pk>/', views.toggle_favorite, name='toggle_favorite'),
    path('report-shop/<int:listing_id>/', views.report_shop, name='report_shop'),
    path('reports/', views.reports, name='reports'),
    path('chatbot/', views.chatbot, name='chatbot'),
]