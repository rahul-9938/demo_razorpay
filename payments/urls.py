# urls.py
from django.urls import path
from .views import create_order, payment_view, verify_payment

urlpatterns = [
    path('', payment_view, name='payment_view'),
    path('create-order/', create_order, name='create-order'),
    path('verify-payment/', verify_payment, name='verify-payment'),
]
