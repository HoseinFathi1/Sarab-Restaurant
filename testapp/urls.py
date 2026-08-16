from django.contrib import admin
from django.urls import path
from testapp.views import home_view , about_view

urlpatterns = [
    path('',home_view ),
    path('about', about_view),

]
