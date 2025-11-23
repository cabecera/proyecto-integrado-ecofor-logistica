from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_clientes, name='lista_clientes'),
    path('<int:pk>/', views.detalle_cliente, name='detalle_cliente'),
]

