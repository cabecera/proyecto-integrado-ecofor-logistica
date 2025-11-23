from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.core.paginator import Paginator
from .models import Carga, EstadoCarga
from .forms import CargaForm, EditarCargaForm
from clientes.models import Cliente
from auditoria.models import Auditoria, TipoAccion


@login_required
def lista_cargas(request):
    """Lista todas las cargas"""
    # Verificar permisos de manera más flexible
    if not (request.user.has_perm('carga.view_carga') or request.user.es_operador() or request.user.es_administrador()):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied("No tienes permisos para ver cargas")

    cargas = Carga.objects.filter(activo=True)

    # Filtros
    estado = request.GET.get('estado', '')
    cliente_id = request.GET.get('cliente', '')

    if estado:
        cargas = cargas.filter(estado=estado)
    if cliente_id:
        cargas = cargas.filter(cliente_id=cliente_id)

    # Búsqueda
    busqueda = request.GET.get('q', '')
    if busqueda:
        cargas = cargas.filter(codigo_barras__icontains=busqueda)

    # Paginación
    paginator = Paginator(cargas, 50)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'cargas': page_obj,
        'estados': EstadoCarga.choices,
        'clientes': Cliente.objects.filter(activo=True),
        'estado_filtro': estado,
        'cliente_filtro': cliente_id,
        'busqueda': busqueda,
    }
    return render(request, 'carga/lista.html', context)


@login_required
def detalle_carga(request, pk):
    """Detalle de una carga"""
    carga = get_object_or_404(Carga, pk=pk)

    # Verificar permisos de manera más flexible
    if not (request.user.has_perm('carga.view_carga') or request.user.es_operador() or request.user.es_administrador()):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied("No tienes permisos para ver cargas")

    context = {
        'carga': carga,
    }
    return render(request, 'carga/detalle.html', context)


@login_required
def crear_carga(request):
    """Crear una nueva carga"""
    # Verificar permisos de manera más flexible
    if not (request.user.has_perm('carga.add_carga') or request.user.es_operador() or request.user.es_administrador()):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied("No tienes permisos para crear cargas")

    if request.method == 'POST':
        form = CargaForm(request.POST)
        if form.is_valid():
            carga = form.save(commit=False)
            # Asignar el usuario que registra
            carga.registrado_por = request.user
            # El código de barras se genera automáticamente en el save()
            carga.save()

            # Registrar en auditoría
            Auditoria.registrar(
                usuario=request.user,
                accion=TipoAccion.CREAR,
                modelo='Carga',
                objeto_id=carga.id,
                detalles=f'Carga {carga.codigo_barras} registrada. Lote: {carga.lote or "N/A"}',
                request=request
            )

            messages.success(request, f'Carga {carga.codigo_barras} registrada correctamente')
            return redirect('detalle_carga', pk=carga.id)
    else:
        form = CargaForm()

    context = {
        'form': form,
        'titulo': 'Registrar Nueva Carga',
    }
    return render(request, 'carga/form.html', context)


@login_required
def editar_carga(request, pk):
    """Editar una carga existente"""
    carga = get_object_or_404(Carga, pk=pk)

    # Verificar permisos de manera más flexible
    if not (request.user.has_perm('carga.change_carga') or request.user.es_operador() or request.user.es_administrador()):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied("No tienes permisos para editar cargas")

    if request.method == 'POST':
        form = EditarCargaForm(request.POST, instance=carga)
        if form.is_valid():
            carga = form.save()

            # Registrar en auditoría
            Auditoria.registrar(
                usuario=request.user,
                accion=TipoAccion.ACTUALIZAR,
                modelo='Carga',
                objeto_id=carga.id,
                detalles=f'Carga {carga.codigo_barras} actualizada',
                request=request
            )

            messages.success(request, f'Carga {carga.codigo_barras} actualizada correctamente')
            return redirect('detalle_carga', pk=pk)
    else:
        form = EditarCargaForm(instance=carga)

    context = {
        'form': form,
        'carga': carga,
        'titulo': 'Editar Carga',
    }
    return render(request, 'carga/form.html', context)


@login_required
def actualizar_estado_carga(request, pk):
    """Actualiza el estado de una carga"""
    carga = get_object_or_404(Carga, pk=pk)

    # Verificar permisos de manera más flexible
    if not (request.user.has_perm('carga.change_carga') or request.user.es_operador() or request.user.es_administrador()):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied("No tienes permisos para actualizar el estado de cargas")

    if request.method == 'POST':
        nuevo_estado = request.POST.get('estado')
        if nuevo_estado in dict(EstadoCarga.choices):
            carga.actualizar_estado(nuevo_estado, request.user)
            messages.success(request, f'Estado actualizado a: {carga.get_estado_display()}')
            return redirect('detalle_carga', pk=pk)

    return redirect('detalle_carga', pk=pk)
