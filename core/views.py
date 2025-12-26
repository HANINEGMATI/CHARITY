from django.shortcuts import render

def landing(request):
    return render(request, 'core/landingPage.html')

def about(request):
    return render(request, 'core/dashboard.html')