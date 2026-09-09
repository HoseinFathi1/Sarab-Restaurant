from django.shortcuts import render

# Create your views here.
def show_site(request):
    return render(request, "test/test.html")

def home(request):

    context = {
        "name": "Hossein",
        "age": 21
    }

    return render(request, "Test/test.html", context)