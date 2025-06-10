from django import forms

class CheckoutForm(forms.Form):
    name = forms.CharField(max_length=100)
    email = forms.EmailField()
    address = forms.CharField(widget=forms.Textarea)
    payment_method = forms.ChoiceField(choices=[
        ('cod', 'Cash on Delivery'),
        ('card', 'Credit/Debit Card'),
        ('paypal', 'PayPal')
    ])

    # Card details (not required unless "card" selected)
    card_number = forms.CharField(required=False, max_length=16)
    card_expiry = forms.CharField(required=False, max_length=5, help_text="MM/YY")
    card_cvv = forms.CharField(required=False, max_length=4)

class CouponApplyForm(forms.Form):
    code = forms.CharField(label="Coupon Code")