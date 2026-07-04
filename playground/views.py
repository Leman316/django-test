from django.shortcuts import render
from django.http import HttpResponse
from rest_framework import viewsets
from .models import Item
from .serializer import ItemSerializer


# Create your views here.
def say_hello(request):
    x = 1
    y = 2

    return render(request, "hello.html", {"name": "Ryan"})
    # return HttpResponse("Hello World")


class ItemViewSet(viewsets.ModelViewSet):
    queryset = Item.objects.all()
    serializer_class = ItemSerializer
