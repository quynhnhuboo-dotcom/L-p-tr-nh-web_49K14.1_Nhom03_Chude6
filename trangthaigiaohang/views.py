from django.shortcuts import render

def index(request):
    return render(request, 'trangthaigiaohang/index.html')

def view_delivery(request, delivery_id):
    return render(request, 'trangthaigiaohang/view_delivery.html', {'delivery_id': delivery_id})
