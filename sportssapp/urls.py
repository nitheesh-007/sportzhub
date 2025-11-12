from django.urls import path
from .import views
from django.contrib.auth.views import LoginView





urlpatterns=[
    path('',views.home,name="home"),
    path('signup',views.signup,name="signup"),
     path('login',views.login_page,name="login"),
     path('logout',views.logout_page,name="logout"),
    

    path('collections',views.collection,name="collections"),
    # path('search/', views.search_products, name='search'),

    path('collections/<str:name>', views.collectionsviews, name='collections'),
    path('collections/<str:cname>/<str:pname>', views.product_detail,name='product_detail'),


    path('favorites/', views.favviewpage, name='fav'),
    path('favorites/remove/<int:fav_id>/', views.remove_fav, name='remove_fav'),
   

    path('cart/', views.cart_page, name='cart'),
    path('cart/remove/<int:cid>/', views.removecart, name='remove_cart'),

    path('cart/add/', views.addtocart, name='add_to_cart'),
    path('fav/', views.add_to_fav, name='add_to_fav'),

    path('checkout/', views.checkout_view, name='checkout_view'),  
    path('checkout_page/', views.checkout_page, name='checkout_page'),  
    path('place_order/', views.place_order, name='place_order'),

    
    

     

    ]