from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Contenedor, EstadoContenedor
from clientes.models import Cliente


@login_required
def lista_contenedores(request):
    """Lista todos los contenedores"""
    # Verificar permisos de manera más flexible
    if not (request.user.has_perm('contenedores.view_contenedor') or request.user.es_operador() or request.user.es_administrador()):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied("No tienes permisos para ver contenedores")

    contenedores = Contenedor.objects.all()

    # Filtros
    estado = request.GET.get('estado', '')
    cliente_id = request.GET.get('cliente', '')

    if estado:
        contenedores = contenedores.filter(estado=estado)
    if cliente_id:
        contenedores = contenedores.filter(cliente_id=cliente_id)

    # Búsqueda
    busqueda = request.GET.get('q', '')
    if busqueda:
        contenedores = contenedores.filter(numero__icontains=busqueda)

    # Paginación
    paginator = Paginator(contenedores, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'contenedores': page_obj,
        'estados': EstadoContenedor.choices,
        'clientes': Cliente.objects.filter(activo=True),
        'estado_filtro': estado,
        'cliente_filtro': cliente_id,
        'busqueda': busqueda,
    }
    return render(request, 'contenedores/lista.html', context)


@login_required
def detalle_contenedor(request, pk):
    """Detalle de un contenedor"""
    contenedor = get_object_or_404(Contenedor, pk=pk)

    # Verificar permisos de manera más flexible
    if not (request.user.has_perm('contenedores.view_contenedor') or request.user.es_operador() or request.user.es_administrador()):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied("No tienes permisos para ver contenedores")

    context = {
        'contenedor': contenedor,
    }
    return render(request, 'contenedores/detalle.html', context)
