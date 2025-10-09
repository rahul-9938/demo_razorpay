from django.urls import path
from .views import ( register_view, login_view, dashboard_view, logout_view)

urlpatterns = [
    path('', dashboard_view, name='dashboard'),
    path('register_view/', register_view, name='register_view'),
    path('login_view/', login_view, name='login_view'),
    path('dashboard/', dashboard_view, name='dashboard'),# for generating Navbar nav-items
    path('logout_view/', logout_view, name='logout_view'),

]


