### 1. Navegar al directorio del proyecto (si no estás ahí)
cd ecofor_logistica

### 2. Crear entorno virtual (si no lo tienes)
python -m venv venv

### 3. Activar entorno virtual
venv\Scripts\activate

### 4. Instalar dependencias
pip install -r requirements.txt

### 5. Aplicar migraciones (si no las has aplicado)
python manage.py migrate

### 6. Crear grupos de usuarios (si no los has creado)
python manage.py crear_grupos

### 7. Crear superusuario (si no lo tenemos)
- python manage.py createsuperuser
- añadir el nombre, email y contraseña

### 8. Ejecutar servidor
python manage.py runserver
