from django.shortcuts import render

def home_page_view(request):
    # به جای HttpResponse از render استفاده می‌کنیم
    return render(request, 'pages/home.html')

def about_page_view(request):
    return render(request, 'pages/about.html')

