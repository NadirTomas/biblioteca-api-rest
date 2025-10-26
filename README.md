# 📚 Sistema de Biblioteca - API REST

## Características

- **Modelos de datos**: Libro y Autor con relación many-to-many
- **API RESTful**: CRUD completo para libros y autores
- **Consultas complejas**: Annotate, aggregate y filtros avanzados
- **Panel de administración**: Interfaz Django Admin personalizada
- **Tests completos**: Unitarios e integración
- **Dockerizado**: Contenedores con PostgreSQL
- **Datos iniciales**: Script de carga automática

## Arquitectura

### Modelos

#### Autor
- `nombre`: Nombre del autor
- `apellido`: Apellido del autor
- `fecha_nacimiento`: Fecha de nacimiento
- `nacionalidad`: Nacionalidad del autor
- `biografia`: Biografía del autor
- `fecha_creacion`: Timestamp de creación
- `fecha_actualizacion`: Timestamp de actualización

#### Libro
- `titulo`: Título del libro
- `autores`: Relación many-to-many con Autor
- `isbn`: Código ISBN único
- `genero`: Género literario
- `editorial`: Editorial del libro
- `fecha_publicacion`: Fecha de publicación
- `numero_paginas`: Número de páginas
- `precio`: Precio del libro
- `descripcion`: Descripción del libro
- `portada`: Imagen de portada
- `stock`: Cantidad en stock
- `activo`: Estado activo/inactivo

## Instalación

### Prerrequisitos

- Docker y Docker Compose
- Git

### Despliegue rápido

```bash
# Clonar el repositorio
git clone https://github.com/NadirTomas/biblioteca-api-rest.git
cd biblioteca-api-rest

# Ejecutar el script de despliegue
./deploy.sh
```

### Despliegue manual

```bash
# Construir y ejecutar contenedores
docker-compose up -d

# Ejecutar migraciones
docker-compose exec web python manage.py migrate

# Cargar datos iniciales
docker-compose exec web python manage.py cargar_datos_iniciales

# Crear superusuario (opcional)
docker-compose exec web python manage.py createsuperuser
```

## Uso

### Acceso a la aplicación

- **API**: http://localhost:8000/api/
- **Admin**: http://localhost:8000/admin/
- **Documentación**: http://localhost:8000/api/ (Browsable API)

### Endpoints principales

#### Autores
- `GET /api/autores/` - Listar autores
- `POST /api/autores/` - Crear autor
- `GET /api/autores/{id}/` - Obtener autor
- `PUT /api/autores/{id}/` - Actualizar autor
- `DELETE /api/autores/{id}/` - Eliminar autor
- `GET /api/autores/{id}/libros/` - Libros de un autor
- `GET /api/autores/estadisticas/` - Estadísticas de autores

#### Libros
- `GET /api/libros/` - Listar libros
- `POST /api/libros/` - Crear libro
- `GET /api/libros/{id}/` - Obtener libro
- `PUT /api/libros/{id}/` - Actualizar libro
- `DELETE /api/libros/{id}/` - Eliminar libro
- `GET /api/libros/nuevos/` - Libros nuevos
- `GET /api/libros/sin-stock/` - Libros sin stock
- `GET /api/libros/estadisticas/` - Estadísticas de libros
- `GET /api/libros/busqueda-avanzada/` - Búsqueda avanzada

### Filtros disponibles

#### Autores
- `nombre`: Búsqueda por nombre
- `apellido`: Búsqueda por apellido
- `nacionalidad`: Filtro por nacionalidad
- `tiene_libros`: Filtro por autores con/sin libros
- `libros_count_min/max`: Rango de cantidad de libros
- `edad_min/max`: Rango de edad

#### Libros
- `titulo`: Búsqueda por título
- `genero`: Filtro por género
- `editorial`: Búsqueda por editorial
- `precio_min/max`: Rango de precios
- `stock_min/max`: Rango de stock
- `activo`: Filtro por estado activo
- `tiene_stock`: Filtro por disponibilidad
- `es_nuevo`: Filtro por libros nuevos
- `autor_nombre`: Búsqueda por autor
- `ano_publicacion`: Filtro por año
- `ano_desde/hasta`: Rango de años

### Ejemplos de consultas

```bash
# Buscar libros de ficción con stock
GET /api/libros/?genero=ficcion&tiene_stock=true

# Buscar autores colombianos con más de 2 libros
GET /api/autores/?nacionalidad=Colombiana&libros_count_min=2

# Búsqueda avanzada de libros
GET /api/libros/busqueda-avanzada/?titulo=cien&genero=ficcion&precio_max=20

# Estadísticas de la biblioteca
GET /api/libros/estadisticas/
```

## Testing

```bash
# Ejecutar todos los tests
docker-compose exec web python manage.py test

# Ejecutar tests específicos
docker-compose exec web python manage.py test biblioteca.tests.AutorModelTest

# Ejecutar tests con cobertura
docker-compose exec web python -m pytest --cov=biblioteca
```

## Docker

### Comandos útiles

```bash
# Ver logs
docker-compose logs -f

# Detener servicios
docker-compose down

# Reiniciar servicios
docker-compose restart

# Acceder al contenedor
docker-compose exec web bash

# Ejecutar comandos Django
docker-compose exec web python manage.py <comando>
```

### Estructura de volúmenes

- `postgres_data`: Datos de PostgreSQL
- `media_volume`: Archivos de media (portadas)

## Desarrollo

### Estructura del proyecto

```
biblioteca-project/
├── biblioteca/              # App principal
│   ├── management/          # Comandos personalizados
│   ├── migrations/          # Migraciones de BD
│   ├── models.py           # Modelos de datos
│   ├── serializers.py      # Serializers de API
│   ├── views.py            # Vistas de API
│   ├── filters.py          # Filtros personalizados
│   ├── admin.py            # Configuración de admin
│   └── tests.py            # Tests
├── biblioteca_project/     # Configuración Django
├── docker-compose.yml      # Configuración Docker
├── Dockerfile             # Imagen Docker
├── requirements.txt       # Dependencias Python
├── deploy.sh             # Script de despliegue
└── README.md             # Documentación
```

## API Documentation

La API incluye documentación interactiva disponible en:
- http://localhost:8000/api/ (Browsable API)
- http://localhost:8000/api/autores/ (Lista de autores)
- http://localhost:8000/api/libros/ (Lista de libros)
