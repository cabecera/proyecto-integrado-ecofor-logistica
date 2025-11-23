from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_cargas, name='lista_cargas'),
    path('crear/', views.crear_carga, name='crear_carga'),
    path('<int:pk>/', views.detalle_carga, name='detalle_carga'),
    path('<int:pk>/editar/', views.editar_carga, name='editar_carga'),
    path('<int:pk>/actualizar-estado/', views.actualizar_estado_carga, name='actualizar_estado_carga'),
]

