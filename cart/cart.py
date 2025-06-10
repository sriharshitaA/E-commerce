from eclora_app.models import Product, Profile
from .models import Coupon

class Cart():
    def __init__(self, request):
        self.session = request.session
        self.request = request

        # Initialize or get the cart from the session
        cart = self.session.get('cart', {})

        # If the session has no cart, initialize an empty cart
        if 'cart' not in self.session:
            self.session['cart'] = {}

        self.cart = cart
        self.coupon_id = self.session.get("coupon_id")
    
    def save(self):
        self.session['cart'] = self.cart
        self.session.modified = True


    def add(self, product, quantity):
        """Add a product to the cart."""
        product_id = str(product.id)
        if product_id in self.cart:
            self.cart[product_id] += quantity  # Increment quantity if product already exists
        else:
            self.cart[product_id] = quantity  # Otherwise, initialize with quantity

        self.save()  # Save the cart to the session

        # Deal with logged-in user
        if self.request.user.is_authenticated:
            current_user = Profile.objects.filter(user__id=self.request.user.id)
            cart_data = str(self.cart).replace("'", '"')  # Convert dict to string format for storage
            current_user.update(old_cart=cart_data)  # Update the user's profile with the cart data

    def update(self, product, quantity):
        """Update the quantity of a product in the cart."""
        product_id = str(product.id)
        if product_id in self.cart:
            self.cart[product_id] = quantity  # Update the quantity

        self.save()  # Save the updated cart to session

        # Deal with logged-in user
        if self.request.user.is_authenticated:
            current_user = Profile.objects.filter(user__id=self.request.user.id)
            cart_data = str(self.cart).replace("'", '"')
            current_user.update(old_cart=cart_data)  # Update profile with new cart

    def delete(self, product):
        """Delete a product from the cart."""
        product_id = str(product.id)
        if product_id in self.cart:
            del self.cart[product_id]  # Remove product from the cart

        self.save()  # Save the updated cart to session

        # Deal with logged-in user
        if self.request.user.is_authenticated:
            current_user = Profile.objects.filter(user__id=self.request.user.id)
            cart_data = str(self.cart).replace("'", '"')
            current_user.update(old_cart=cart_data)  # Remove product from user's profile cart

    def cart_total(self):
        """Calculate the total price of all items in the cart."""
        total = 0
        product_ids = self.cart.keys()  # Get product ids from cart
        products = Product.objects.filter(id__in=product_ids)

        for product in products:
            quantity = self.cart[str(product.id)]
            total += product.price * quantity

        return total

    def apply_coupon(self, coupon):
        self.session["coupon_id"] = coupon.id
        self.session.modified = True
        
    def get_discount(self):
        if self.coupon_id:
            try:
                coupon = Coupon.objects.get(id=self.coupon_id)
                if coupon.is_valid():
                    return (coupon.discount / 100) * self.cart_total()
            except Coupon.DoesNotExist:
                pass
        return 0

    def get_total_price_after_discount(self):
        return self.cart_total() - self.get_discount()
    
    def __len__(self):
        """Return the total number of items in the cart."""
        return len(self.cart)

    def get_prods(self):
        """Return the products in the cart."""
        product_ids = self.cart.keys()
        return Product.objects.filter(id__in=product_ids)

    def get_quants(self):
        """Return the quantities of the products in the cart."""
        return self.cart
