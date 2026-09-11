from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from .models import Product, Brand, Category, ProductListing, ShopReport

def login_view(request):
    return render(request, 'login.html')

def dashboard(request):
    q = request.GET.get('q', '')
    products_query = Product.objects.prefetch_related('listings').order_by('-id')
    
    if q:
        products_query = products_query.filter(
            Q(name__icontains=q) |
            Q(product_category__name__icontains=q) |
            Q(product_brand__name__icontains=q)
        )
        
    # จัดกลุ่มสินค้าตามหมวดหมู่
    grouped_products = {}
    for p in products_query:
        cat = p.product_category.name if p.product_category else "สินค้าทั่วไป"
        if cat not in grouped_products:
            grouped_products[cat] = []
        grouped_products[cat].append(p)
        
    fav_ids = request.session.get('favorites', [])
    fav_ids_int = [int(x) for x in fav_ids if x.isdigit()]

    return render(request, 'dashboard.html', {
        'grouped_products': grouped_products.items(),
        'q': q,
        'fav_ids': fav_ids_int
    })

def product_detail(request, pk):
    product = get_object_or_404(Product.objects.prefetch_related('listings'), pk=pk)
    fav_ids = request.session.get('favorites', [])
    is_favorite = str(pk) in fav_ids
    return render(request, 'product_detail.html', {'product': product, 'is_favorite': is_favorite})

def toggle_favorite(request, pk):
    pk_str = str(pk)
    favorites = request.session.get('favorites', [])
    if pk_str in favorites:
        favorites.remove(pk_str)
    else:
        favorites.append(pk_str)
    request.session['favorites'] = favorites
    return redirect(request.META.get('HTTP_REFERER', '/'))

def flash_sale(request):
    return render(request, 'flash_sale.html')

def brands(request):
    brands_list = Brand.objects.all()
    return render(request, 'brands.html', {'brands': brands_list})

def categories(request):
    categories_list = Category.objects.all()
    return render(request, 'categories.html', {'categories': categories_list})

def favorites(request):
    fav_ids = request.session.get('favorites', [])
    fav_ids_int = [int(x) for x in fav_ids if x.isdigit()]
    products = Product.objects.filter(id__in=fav_ids_int)
    return render(request, 'favorites.html', {'products': products, 'fav_ids': fav_ids_int})

def chatbot(request):
    return render(request, 'chatbot.html')

def report_shop(request, listing_id):
    listing = get_object_or_404(ProductListing, pk=listing_id)
    if request.method == 'POST':
        ShopReport.objects.create(listing=listing, reason=request.POST['reason'])
    return redirect('product_detail', pk=listing.product_id)

def reports(request):
    reports_list = ShopReport.objects.select_related('listing__product').order_by('-created_at')
    return render(request, 'reports.html', {'reports': reports_list})

def add_product(request):
    if request.method == 'POST':
        Product.objects.create(
            name=request.POST['name'],
            official_price=request.POST['official_price'],
            product_brand_id=request.POST.get('product_brand') or None,
            product_category_id=request.POST.get('product_category') or None,
            image_url=request.POST.get('image_url') or None,
        )
        return redirect('dashboard')
    return render(request, 'add_product.html', {
        'brands': Brand.objects.all(),
        'categories': Category.objects.all(),
    })
