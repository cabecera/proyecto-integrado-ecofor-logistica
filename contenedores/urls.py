from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_contenedores, name='lista_contenedores'),
    path('<int:pk>/', views.detalle_contenedor, name='detalle_contenedor'),
]

