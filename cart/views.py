from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from eclora_app.models import Product
from .models import Order, OrderItem
from .cart import Cart
from .forms import CheckoutForm
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string


# ----------------- Cart Views -----------------

def cart_summary(request):
    cart = Cart(request)
    cart_products = cart.get_prods()
    quantities = cart.get_quants()
    totals = cart.cart_total()

    return render(request, "cart_summary.html", {
        "cart_products": cart_products,
        "cart_quantities": quantities,
        "totals": totals
    })

@require_POST
def cart_update(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    new_quantity = int(request.POST.get('quantity', 1))
    cart.update(product, new_quantity)
    messages.success(request, "Cart updated successfully.")
    return redirect('cart_summary')


@require_POST
def cart_delete(request, product_id):
    cart = Cart(request)
    product = get_object_or_404(Product, id=product_id)
    cart.delete(product)
    messages.success(request, "Item removed from cart.")
    return redirect('cart_summary')

# ----------------- Order Views -----------------

@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'my_orders.html', {'orders': orders})

@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    items = order.items.all()

    # Compute individual item subtotals
    item_list = []
    for item in items:
        subtotal = item.quantity * item.price
        item_list.append({
            'product': item.product,
            'quantity': item.quantity,
            'price': item.price,
            'subtotal': subtotal,
        })

    return render(request, 'order_detail.html', {
        'order': order,
        'items': item_list,
    })


# ----------------- Checkout View -----------------

from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string

def checkout(request):
    from .cart import Cart  # Ensure you import this at the top if not already

    cart = Cart(request)
    cart_data = request.session.get('cart', {})
    if not cart_data:
        messages.error(request, "Your cart is empty.")
        return redirect('cart_summary')

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            payment_method = form.cleaned_data['payment_method']

            # Validate card info if payment method is card
            if payment_method == 'card' and not all([
                form.cleaned_data.get('card_number'),
                form.cleaned_data.get('card_expiry'),
                form.cleaned_data.get('card_cvv')
            ]):
                messages.error(request, "Please fill out all card details.")
                return render(request, 'checkout.html', {'form': form})

            # Redirect if PayPal is selected
            if payment_method == 'paypal':
                return redirect('https://www.sandbox.paypal.com/')

            # Get coupon from session if applied
            coupon = None
            coupon_id = request.session.get('coupon_id')
            if coupon_id:
                try:
                    coupon = Coupon.objects.get(id=coupon_id)
                except Coupon.DoesNotExist:
                    coupon = None

            # Calculate prices using Cart methods
            subtotal = cart.cart_total()
            discount_amount = cart.get_discount()
            final_total = cart.get_total_price_after_discount()

            # Create the order
            order = Order.objects.create(
                user=request.user if request.user.is_authenticated else None,
                name=form.cleaned_data['name'],
                email=form.cleaned_data['email'],
                address=form.cleaned_data['address'],
                payment_method=payment_method,
                status='pending',
                coupon=coupon,
            )

            # Create order items
            item_list = []
            for product_id, quantity in cart_data.items():
                product = get_object_or_404(Product, id=product_id)
                subtotal = product.price * quantity
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=quantity,
                    price=product.price
                )
                item_list.append({
                    'product': product,
                    'quantity': quantity,
                    'price': product.price,
                    'subtotal': subtotal
                })

            # Send confirmation email
            subject = f"Order #{order.id} Confirmation"
            from_email = 'shop@eclora.com'
            to = order.email
            text_content = f"Thanks for your order #{order.id}!"

            html_content = render_to_string('emails/order_confirmation.html', {
                'order': order,
                'items': item_list,
                'total': subtotal,
                'discount_amount': discount_amount,
                'final_total': final_total,
                'coupon': coupon,
            })

            msg = EmailMultiAlternatives(subject, text_content, from_email, [to])
            msg.attach_alternative(html_content, "text/html")
            msg.send()

            # Clear session cart and coupon after successful order
            request.session['cart'] = {}
            request.session.pop('coupon_id', None)
            request.session.modified = True

            # Render success page
            return render(request, 'checkout_success.html', {
                'name': form.cleaned_data['name'],
                'order': order,
                'items': item_list,
                'total': subtotal,
                'discount_amount': discount_amount,
                'final_total': final_total,
                'coupon': coupon,
            })

        else:
            messages.error(request, "Please fill in all required fields correctly.")
    else:
        form = CheckoutForm()

    return render(request, 'checkout.html', {'form': form})



from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, get_object_or_404
from .models import Order
from django.core.mail import send_mail
from django.conf import settings

@login_required
def cancel_order(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    if order.status not in ['pending', 'confirmed']:
        messages.error(request, "You can only cancel orders that haven't been shipped.")
        return redirect('my_orders')

    order.status = 'cancelled'
    order.save()
    messages.success(request, f"Order #{order.id} has been cancelled.")
    send_mail(
        subject=f"Order Cancellation - #{order.id}",
        message="Your order has been successfully cancelled. A refund will be processed shortly.",
        from_email='shop@eclora.com',  
        recipient_list=[order.email],
        fail_silently=False,
    )
    if order.payment_method != 'cod':
        messages.info(request, f"A refund will be issued to your original payment method.")
    return redirect('my_orders')


from .models import Coupon
from .forms import CouponApplyForm
from django.utils import timezone
from django.views.decorators.http import require_POST

@require_POST
def apply_coupon(request):
    now = timezone.now()
    form = CouponApplyForm(request.POST)
    if form.is_valid():
        code = form.cleaned_data['code']
        try:
            coupon = Coupon.objects.get(code__iexact=code,
                                        valid_from__lte=now,
                                        valid_to__gte=now,
                                        active=True)
            request.session['coupon_id'] = coupon.id
            messages.success(request, f"Coupon '{code}' applied!")
        except Coupon.DoesNotExist:
            request.session['coupon_id'] = None
            messages.error(request, "Invalid or expired coupon.")
    return redirect('cart_summary')

