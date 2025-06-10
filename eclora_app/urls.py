from django.urls import include, path
from . import views

urlpatterns = [
    path('', views.index,name="index"),
    path('about/', views.about,name="about"),
    path('login/', views.login_user,name="login"),
    path('logout/', views.logout_user,name="logout"),
    path('register/', views.register_user,name="register"),
    path('category/<str:category>/<int:price>/', views.filters, name="filters"),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name="add_to_cart"),
    path('category/<str:category>/', views.category_view, name="category_view"),
    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('wishlist/add/<int:product_id>/', views.add_to_wishlist, name='add_to_wishlist'),
    path('wishlist/remove/<int:product_id>/', views.remove_from_wishlist, name='remove_from_wishlist'),
    path('submit-rating/', views.submit_rating, name='submit_rating'),
    path('clear-cart-wishlist/', views.clear_cart_and_wishlist, name='clear_cart_and_wishlist'),

]
