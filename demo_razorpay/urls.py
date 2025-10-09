from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path('account/', include('account.urls')),
    path('payment/', include('payments.urls')), # Include the URLs from the razorpayapp
]
