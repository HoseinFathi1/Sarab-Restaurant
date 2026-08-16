from django.shortcuts import render

from django.http import HttpResponse

def home_view(request):
    return HttpResponse("Home")


def about_view(request):
    return HttpResponse("about")

