from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Cliente
from auditoria.models import Auditoria, TipoAccion


@login_required
def lista_clientes(request):
    """Lista todos los clientes"""
    # Verificar permisos de manera más flexible
    if not (request.user.has_perm('clientes.view_cliente') or request.user.es_operador() or request.user.es_administrador()):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied("No tienes permisos para ver clientes")

    clientes = Cliente.objects.filter(activo=True)

    # Búsqueda
    busqueda = request.GET.get('q', '')
    if busqueda:
        clientes = clientes.filter(
            nombre__icontains=busqueda
        ) | clientes.filter(
            rut__icontains=busqueda
        )

    # Paginación
    paginator = Paginator(clientes, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'clientes': page_obj,
        'busqueda': busqueda,
    }
    return render(request, 'clientes/lista.html', context)


@login_required
def detalle_cliente(request, pk):
    """Detalle de un cliente"""
    cliente = get_object_or_404(Cliente, pk=pk)

    # Verificar permisos de manera más flexible
    if not (request.user.has_perm('clientes.view_cliente') or request.user.es_operador() or request.user.es_administrador()):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied("No tienes permisos para ver clientes")

    context = {
        'cliente': cliente,
    }
    return render(request, 'clientes/detalle.html', context)
