from django.shortcuts import render

def index(request):
    """Serve the frontend application."""
    return render(request, 'index.html')
