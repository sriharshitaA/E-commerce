def cart_item_count(request):
    cart = request.session.get('cart', {})
    total_items = sum(cart.values())
    return {'cart_count': total_items}

from .models import Wishlist

def wishlist_context(request):
    if request.user.is_authenticated:
        wishlist_product_ids = Wishlist.objects.filter(user=request.user).values_list('product_id', flat=True)
        wishlist_count = Wishlist.objects.filter(user=request.user).count()
    else:
        wishlist_product_ids = []
        wishlist_count = 0

    return {
        'user_wishlist': list(wishlist_product_ids),
        'wishlist_count': wishlist_count,
    }
