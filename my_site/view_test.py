from django.http import HttpResponse

def viewtest(request):
    return HttpResponse("hi")