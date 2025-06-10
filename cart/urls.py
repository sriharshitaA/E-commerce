from django.urls import include, path
from . import views

urlpatterns = [
    path('', views.cart_summary, name='cart_summary'),
    path('update/<int:product_id>/', views.cart_update, name='cart_update'),
    path('delete/<int:product_id>/', views.cart_delete, name='cart_delete'),
    path('checkout/', views.checkout, name='checkout'),
    path('my-orders/', views.my_orders, name='my_orders'),
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),
    path('orders/cancel/<int:order_id>/', views.cancel_order, name='cancel_order'),
    path('apply-coupon/', views.apply_coupon, name='apply_coupon'),
    path('cart/', views.cart_summary, name='cart_summary'),

]
