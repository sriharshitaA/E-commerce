from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.db.models import Avg
from eclora_app.models import Category, Product
from .forms import SignUpForm
from collections import defaultdict
from django.http import JsonResponse


# ----------------- Pages -----------------

def about(request):
    return render(request, 'about.html', {})


from collections import defaultdict
from django.db.models import Avg
from django.shortcuts import render
from eclora_app.models import Product

from django.db.models import Sum

def index(request):
    from cart.models import OrderItem  # Or wherever your OrderItem model is
    
    # Determine best seller by highest quantity sold
    best_seller_data = (
        OrderItem.objects.values('product')
        .annotate(total_sold=Sum('quantity'))
        .order_by('-total_sold')
        .first()
    )

    best_seller = None
    if best_seller_data:
        best_seller = Product.objects.get(id=best_seller_data['product'])

    # Fetch and annotate products as before
    products = Product.objects.select_related('category').annotate(avg_rating=Avg('reviews__rating'))
    grouped_products = defaultdict(list)
    for product in products:
        grouped_products[product.category.name].append(product)

    return render(request, 'index.html', {
        'grouped_products': dict(grouped_products),
        'stars': [1, 2, 3, 4, 5],
        'best_seller': best_seller,
    })



from django.shortcuts import get_object_or_404, redirect, render
from django.contrib import messages
from .models import Product, Category, Review, Customer, Review

from django.db.models import Avg
from cart.models import OrderItem  # Assuming cart is your app for orders

def category_view(request, category):
    products = Product.objects.select_related('category').filter(category__name=category)
    category_obj = get_object_or_404(Category, name=category)

    if not products.exists():
        messages.error(request, "That category does not exist or has no products.")
        return redirect('index')

    # Annotate average rating
    products = products.annotate(avg_rating=Avg('reviews__rating'))

    # Sorting logic
    sort_option = request.GET.get('sort')
    if sort_option == 'low_to_high':
        products = products.order_by('price')
    elif sort_option == 'high_to_low':
        products = products.order_by('-price')
    elif sort_option == 'rating':
        products = products.order_by('-avg_rating')
    elif sort_option == 'alphabetical':
        products = products.order_by('name')

    # Best seller logic
    best_seller = Product.objects.order_by('-total_sales').first()

    purchased_product_ids = []
    user_ratings = {}

    if request.user.is_authenticated:
        try:
            customer = request.user.customer  # get related Customer
        except Customer.DoesNotExist:
            customer = None

        if customer:
            # Get purchased product IDs for this customer
            purchased_product_ids = OrderItem.objects.filter(
                order__customer=customer,
                product__in=products
            ).values_list('product_id', flat=True).distinct()

            user_ratings = {
        r.product.id: r.rating
        for r in Review.objects.filter(user=request.user)
    }

        # Attach user_rating attribute to each product (optional, if you want to use it in template)
        for product in products:
            product.user_rating = user_ratings.get(product.id, 0)

    return render(request, 'category.html', {
        'products': products,
        'category': category_obj,
        'best_seller': best_seller,
        'purchased_product_ids': list(purchased_product_ids),
        'stars': [1, 2, 3, 4, 5],  # Assuming you want to show 5 stars
        'user_ratings': user_ratings,
    })



def filters(request, category, price):
    try:
        price = float(price)
    except ValueError:
        messages.error(request, "Invalid price filter.")
        return redirect('category_view', category=category)

    products = Product.objects.select_related('category').filter(
        category__name=category,
        price__lte=price
    )

    if not products.exists():
        messages.error(request, "No products found within this price range.")
        return redirect('category_view', category=category)

    sort_option = request.GET.get('sort')
    if sort_option == 'low_to_high':
        products = products.order_by('price')
    elif sort_option == 'high_to_low':
        products = products.order_by('-price')

    return render(request, 'category.html', {
        'products': products,
        'category': get_object_or_404(Category, name=category),
        'price': price
    })


# ----------------- Auth -----------------

def login_user(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, "You have been Logged in successfully!")
            return redirect('index')
        else:
            messages.error(request, "Invalid username or password")
            return redirect('login')
    else:
        return render(request, 'login.html', {})


def logout_user(request):
    logout(request)
    messages.success(request, "You have been successfully logged out.")
    return redirect('index')


def register_user(request):
    form = SignUpForm()
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            form.save()
            username = form.cleaned_data['username']
            password = form.cleaned_data['password1']
            user = authenticate(username=username, password=password)
            login(request, user)
            messages.success(request, "You have been successfully registered!")
            return redirect('index')
        else:
            messages.error(request, "Invalid form")
            return redirect('register')
    else:
        return render(request, 'register.html', {'form': form})


# ----------------- Cart -----------------

from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from eclora_app.models import Product

def add_to_cart(request, product_id):
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        product = get_object_or_404(Product, id=product_id)

        cart = request.session.get('cart', {})
        str_id = str(product_id)

        if str_id in cart:
            cart[str_id] += quantity
        else:
            cart[str_id] = quantity

        request.session['cart'] = cart
        request.session.modified = True

        total_items = sum(cart.values())

        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({
                'success': True,
                'message': f"{product.name} added to your cart.",
                'total_items': total_items
            })

        messages.success(request, f"{product.name} added to your cart.")
        return redirect('index')
    
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Product, Wishlist

@login_required
def add_to_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    Wishlist.objects.get_or_create(user=request.user, product=product)
    return redirect('wishlist')

@login_required
def remove_from_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    Wishlist.objects.filter(user=request.user, product=product).delete()
    return redirect('wishlist')

@login_required
def wishlist_view(request):
    wishlist_items = Wishlist.objects.filter(user=request.user).select_related('product')
    user_wishlist_product_ids = wishlist_items.values_list('product_id', flat=True)
    context = {
        'wishlist_items': wishlist_items,
        'user_wishlist': list(user_wishlist_product_ids),  
    }
    return render(request, 'wishlist.html', context)

from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse

@csrf_exempt
def clear_cart_and_wishlist(request):
    if request.method == 'POST':
        request.session['cart'] = {}
        request.session.pop('coupon_id', None)
        request.session.modified = True

        if request.user.is_authenticated:
            from .models import Wishlist
            Wishlist.objects.filter(user=request.user).delete()

        return JsonResponse({'status': 'success'})

    return JsonResponse({'status': 'invalid request'}, status=400)


from .models import Product, Order, Review
from .forms import ReviewForm
from django.contrib.auth.decorators import login_required

@login_required
def product_detail(request, product_id):
    product = Product.objects.get(id=product_id)
    reviews = Review.objects.filter(product=product)

    has_purchased = Order.objects.filter(
        order__user=request.user,
        product=product
    ).exists()

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if has_purchased and form.is_valid():
            review = form.save(commit=False)
            review.user = request.user
            review.product = product
            review.save()
            return redirect('order_detail', product_id=product.id)
    else:
        form = ReviewForm()

    return render(request, 'order_detail.html', {
        'product': product,
        'reviews': reviews,
        'form': form,
        'has_purchased': has_purchased,
    })

from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
import json
from .models import Product, Review

@require_POST
@login_required
def submit_rating(request):
    try:
        data = json.loads(request.body)
        product_id = data.get("product_id")
        rating_value = int(data.get("rating"))

        product = Product.objects.get(id=product_id)

        # Save or update rating
        Review.objects.update_or_create(
            user=request.user,
            product=product,
            defaults={"rating": rating_value}
        )

        return JsonResponse({"success": True})
    
    except Exception as e:
        return JsonResponse({"success": False, "error": str(e)})
