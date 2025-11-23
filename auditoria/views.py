from django.shortcuts import render
from django.contrib.auth.decorators import login_required, permission_required
from django.core.paginator import Paginator
from .models import Auditoria, TipoAccion


@login_required
@permission_required('auditoria.view_auditoria', raise_exception=True)
def lista_auditoria(request):
    """Lista los registros de auditoría"""
    registros = Auditoria.objects.all()

    # Filtros
    usuario_id = request.GET.get('usuario', '')
    accion = request.GET.get('accion', '')
    modelo = request.GET.get('modelo', '')

    if usuario_id:
        registros = registros.filter(usuario_id=usuario_id)
    if accion:
        registros = registros.filter(accion=accion)
    if modelo:
        registros = registros.filter(modelo__icontains=modelo)

    # Paginación
    paginator = Paginator(registros, 50)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'registros': page_obj,
        'acciones': TipoAccion.choices,
    }
    return render(request, 'auditoria/lista.html', context)
