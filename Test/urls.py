from django.contrib import admin
from django.urls import path
from . import views  # یا هر ویویی که درون اپ Test دارید

urlpatterns = [
    path('', views.home, name='home'),  # به جای include، مستقیماً به view متصل کنید
    path('site',views.home),
]