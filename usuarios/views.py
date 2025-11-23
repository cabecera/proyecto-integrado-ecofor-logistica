from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib import messages
from django.views.decorators.csrf import csrf_protect
from django.core.paginator import Paginator
from .models import Usuario
from .forms import UsuarioForm, EditarUsuarioForm
from auditoria.models import Auditoria, TipoAccion


@csrf_protect
def login_view(request):
    """Vista de login personalizada"""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        if username and password:
            user = authenticate(request, username=username, password=password)
            if user is not None:
                if user.is_active:
                    login(request, user)
                    # Registrar en auditoría
                    Auditoria.registrar(
                        usuario=user,
                        accion=TipoAccion.LOGIN,
                        modelo='Usuario',
                        objeto_id=user.id,
                        detalles=f'Usuario {user.username} inició sesión',
                        request=request
                    )
                    messages.success(request, f'Bienvenido, {user.get_full_name() or user.username}')
                    return redirect('dashboard')
                else:
                    messages.error(request, 'Tu cuenta está desactivada')
            else:
                messages.error(request, 'Usuario o contraseña incorrectos')
        else:
            messages.error(request, 'Por favor completa todos los campos')

    return render(request, 'usuarios/login.html')


@login_required
def dashboard(request):
    """Dashboard principal con contenido según el rol del usuario"""
    usuario = request.user

    context = {
        'usuario': usuario,
    }

    # Estadísticas según el rol
    if usuario.es_administrador():
        from clientes.models import Cliente
        from carga.models import Carga
        from contenedores.models import Contenedor
        from documentos.models import Documento

        context.update({
            'total_clientes': Cliente.objects.filter(activo=True).count(),
            'total_cargas': Carga.objects.filter(activo=True).count(),
            'total_contenedores': Contenedor.objects.all().count(),
            'documentos_pendientes': Documento.objects.filter(estado='pendiente').count(),
        })
        template = 'usuarios/dashboard_admin.html'

    elif usuario.es_operador():
        from carga.models import Carga
        from contenedores.models import Contenedor

        context.update({
            'cargas_pendientes': Carga.objects.filter(
                estado__in=['recibida', 'etiquetada']
            ).count(),
            'contenedores_preparacion': Contenedor.objects.filter(
                estado='en_preparacion'
            ).count(),
        })
        template = 'usuarios/dashboard_operador.html'

    elif usuario.es_cliente():
        from clientes.models import Cliente
        from contenedores.models import Contenedor
        from documentos.models import Documento

        # Buscar el cliente asociado a este usuario
        cliente = Cliente.objects.filter(usuario_asociado=usuario).first()

        if cliente:
            context.update({
                'cliente': cliente,
                'mis_contenedores': Contenedor.objects.filter(cliente=cliente).count(),
                'mis_documentos': Documento.objects.filter(cliente=cliente).count(),
            })
        template = 'usuarios/dashboard_cliente.html'

    elif usuario.es_documental():
        from documentos.models import Documento

        context.update({
            'documentos_pendientes': Documento.objects.filter(estado='pendiente').count(),
            'documentos_recientes': Documento.objects.all()[:10],
        })
        template = 'usuarios/dashboard_documental.html'

    else:
        template = 'usuarios/dashboard.html'

    return render(request, template, context)


@login_required
@permission_required('usuarios.add_usuario', raise_exception=True)
def lista_usuarios(request):
    """Lista todos los usuarios"""
    usuarios = Usuario.objects.all()

    # Búsqueda
    busqueda = request.GET.get('q', '')
    if busqueda:
        usuarios = usuarios.filter(
            username__icontains=busqueda
        ) | usuarios.filter(
            email__icontains=busqueda
        ) | usuarios.filter(
            first_name__icontains=busqueda
        ) | usuarios.filter(
            last_name__icontains=busqueda
        )

    # Paginación
    paginator = Paginator(usuarios, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'usuarios': page_obj,
        'busqueda': busqueda,
    }
    return render(request, 'usuarios/lista.html', context)


@login_required
@permission_required('usuarios.add_usuario', raise_exception=True)
def crear_usuario(request):
    """Crear un nuevo usuario"""
    if request.method == 'POST':
        form = UsuarioForm(request.POST)
        if form.is_valid():
            usuario = form.save()

            # Registrar en auditoría
            Auditoria.registrar(
                usuario=request.user,
                accion=TipoAccion.CREAR,
                modelo='Usuario',
                objeto_id=usuario.id,
                detalles=f'Usuario {usuario.username} creado con rol {usuario.get_grupo_display()}',
                request=request
            )

            messages.success(request, f'Usuario {usuario.username} creado correctamente')
            return redirect('lista_usuarios')
    else:
        form = UsuarioForm()

    context = {
        'form': form,
        'titulo': 'Crear Usuario',
    }
    return render(request, 'usuarios/form.html', context)


@login_required
@permission_required('usuarios.change_usuario', raise_exception=True)
def editar_usuario(request, pk):
    """Editar un usuario existente"""
    usuario = get_object_or_404(Usuario, pk=pk)

    if request.method == 'POST':
        form = EditarUsuarioForm(request.POST, instance=usuario)
        if form.is_valid():
            usuario = form.save()

            # Registrar en auditoría
            Auditoria.registrar(
                usuario=request.user,
                accion=TipoAccion.ACTUALIZAR,
                modelo='Usuario',
                objeto_id=usuario.id,
                detalles=f'Usuario {usuario.username} actualizado',
                request=request
            )

            messages.success(request, f'Usuario {usuario.username} actualizado correctamente')
            return redirect('lista_usuarios')
    else:
        form = EditarUsuarioForm(instance=usuario)

    context = {
        'form': form,
        'usuario': usuario,
        'titulo': 'Editar Usuario',
    }
    return render(request, 'usuarios/form.html', context)


@login_required
@permission_required('usuarios.view_usuario', raise_exception=True)
def detalle_usuario(request, pk):
    """Detalle de un usuario"""
    usuario = get_object_or_404(Usuario, pk=pk)

    context = {
        'usuario': usuario,
    }
    return render(request, 'usuarios/detalle.html', context)
