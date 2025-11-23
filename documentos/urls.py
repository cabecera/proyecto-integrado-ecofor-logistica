from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_documentos, name='lista_documentos'),
    path('subir/', views.subir_documento, name='subir_documento'),
    path('<int:pk>/', views.detalle_documento, name='detalle_documento'),
    path('<int:pk>/descargar/', views.descargar_documento, name='descargar_documento'),
    path('<int:pk>/aprobar/', views.aprobar_documento, name='aprobar_documento'),
]

