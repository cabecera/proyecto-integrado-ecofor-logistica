from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import FileResponse, Http404
from django.conf import settings
import os
from .models import Documento, TipoDocumento, EstadoDocumento
from clientes.models import Cliente
from contenedores.models import Contenedor
from auditoria.models import Auditoria, TipoAccion


@login_required
def lista_documentos(request):
    """Lista todos los documentos"""
    # Verificar permisos de manera más flexible
    if not (request.user.has_perm('documentos.view_documento') or request.user.es_operador() or request.user.es_administrador() or request.user.es_documental()):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied("No tienes permisos para ver documentos")

    documentos = Documento.objects.all()

    # Filtros
    tipo = request.GET.get('tipo', '')
    estado = request.GET.get('estado', '')
    cliente_id = request.GET.get('cliente', '')

    if tipo:
        documentos = documentos.filter(tipo=tipo)
    if estado:
        documentos = documentos.filter(estado=estado)
    if cliente_id:
        documentos = documentos.filter(cliente_id=cliente_id)

    # Búsqueda
    busqueda = request.GET.get('q', '')
    if busqueda:
        documentos = documentos.filter(nombre__icontains=busqueda)

    # Paginación
    paginator = Paginator(documentos, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'documentos': page_obj,
        'tipos': TipoDocumento.choices,
        'estados': EstadoDocumento.choices,
        'clientes': Cliente.objects.filter(activo=True),
        'tipo_filtro': tipo,
        'estado_filtro': estado,
        'cliente_filtro': cliente_id,
        'busqueda': busqueda,
    }
    return render(request, 'documentos/lista.html', context)


@login_required
def detalle_documento(request, pk):
    """Detalle de un documento"""
    documento = get_object_or_404(Documento, pk=pk)

    # Verificar permisos de manera más flexible
    if not (request.user.has_perm('documentos.view_documento') or request.user.es_operador() or request.user.es_administrador() or request.user.es_documental()):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied("No tienes permisos para ver documentos")

    context = {
        'documento': documento,
    }
    return render(request, 'documentos/detalle.html', context)


@login_required
def subir_documento(request):
    """Subir un nuevo documento"""
    # Verificar permisos de manera más flexible
    if not (request.user.has_perm('documentos.add_documento') or request.user.es_operador() or request.user.es_administrador() or request.user.es_documental()):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied("No tienes permisos para subir documentos")

    if request.method == 'POST':
        tipo = request.POST.get('tipo')
        nombre = request.POST.get('nombre')
        archivo = request.FILES.get('archivo')
        cliente_id = request.POST.get('cliente')
        contenedor_id = request.POST.get('contenedor')
        descripcion = request.POST.get('descripcion', '')

        if tipo and nombre and archivo:
            documento = Documento.objects.create(
                tipo=tipo,
                nombre=nombre,
                archivo=archivo,
                cliente_id=cliente_id if cliente_id else None,
                contenedor_id=contenedor_id if contenedor_id else None,
                descripcion=descripcion,
                subido_por=request.user
            )

            # Registrar en auditoría
            Auditoria.registrar(
                usuario=request.user,
                accion=TipoAccion.SUBIR_DOCUMENTO,
                modelo='Documento',
                objeto_id=documento.id,
                detalles=f'Documento {nombre} subido',
                request=request
            )

            messages.success(request, 'Documento subido correctamente')
            return redirect('detalle_documento', pk=documento.id)
        else:
            messages.error(request, 'Por favor completa todos los campos requeridos')

    context = {
        'tipos': TipoDocumento.choices,
        'clientes': Cliente.objects.filter(activo=True),
        'contenedores': Contenedor.objects.all(),
    }
    return render(request, 'documentos/subir.html', context)


@login_required
def descargar_documento(request, pk):
    """Descarga un documento"""
    documento = get_object_or_404(Documento, pk=pk)

    # Verificar permisos de manera más flexible
    if not (request.user.has_perm('documentos.view_documento') or request.user.es_operador() or request.user.es_administrador() or request.user.es_documental() or request.user.es_cliente()):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied("No tienes permisos para descargar documentos")

    if documento.archivo and os.path.exists(documento.archivo.path):
        # Registrar descarga en auditoría
        Auditoria.registrar(
            usuario=request.user,
            accion=TipoAccion.DESCARGAR_DOCUMENTO,
            modelo='Documento',
            objeto_id=documento.id,
            detalles=f'Documento {documento.nombre} descargado',
            request=request
        )

        return FileResponse(
            open(documento.archivo.path, 'rb'),
            as_attachment=True,
            filename=documento.archivo.name.split('/')[-1]
        )

    raise Http404('Documento no encontrado')


@login_required
def aprobar_documento(request, pk):
    """Aprueba un documento"""
    documento = get_object_or_404(Documento, pk=pk)

    # Verificar permisos de manera más flexible
    if not (request.user.has_perm('documentos.change_documento') or request.user.es_administrador() or request.user.es_documental()):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied("No tienes permisos para aprobar documentos")

    if request.method == 'POST':
        documento.aprobar(request.user)

        # Registrar en auditoría
        Auditoria.registrar(
            usuario=request.user,
            accion=TipoAccion.APROBAR_DOCUMENTO,
            modelo='Documento',
            objeto_id=documento.id,
            detalles=f'Documento {documento.nombre} aprobado',
            request=request
        )

        messages.success(request, 'Documento aprobado correctamente')

    return redirect('detalle_documento', pk=pk)
