from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Count, Avg, Q, F, Case, When, IntegerField, Min, Max
from django.db.models.functions import ExtractYear, Concat
from django.db.models import CharField
from .models import Autor, Libro
from .serializers import (
    AutorSerializer, LibroSerializer, LibroListSerializer, 
    AutorListSerializer
)
from .filters import LibroFilter, AutorFilter


class AutorViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Autor"""
    queryset = Autor.objects.all()
    serializer_class = AutorSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = AutorFilter
    search_fields = ['nombre', 'apellido', 'nacionalidad', 'biografia']
    ordering_fields = ['nombre', 'apellido', 'fecha_nacimiento', 'fecha_creacion']
    ordering = ['apellido', 'nombre']

    def get_serializer_class(self):
        if self.action == 'list':
            return AutorListSerializer
        return AutorSerializer

    @action(detail=True, methods=['get'])
    def libros(self, request, pk=None):
        """Obtener todos los libros de un autor específico"""
        autor = self.get_object()
        libros = autor.libros.filter(activo=True)
        
        # Aplicar filtros si existen
        genero = request.query_params.get('genero')
        if genero:
            libros = libros.filter(genero=genero)
        
        # Ordenar por fecha de publicación
        orden = request.query_params.get('orden', 'fecha_publicacion')
        if orden in ['fecha_publicacion', 'titulo', 'precio']:
            libros = libros.order_by(orden)
        
        serializer = LibroListSerializer(libros, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def estadisticas(self, request):
        """Estadísticas generales de autores"""
        total_autores = Autor.objects.count()
        autores_con_libros = Autor.objects.annotate(
            libros_count=Count('libros')
        ).filter(libros_count__gt=0).count()
        
        # Top 5 autores con más libros
        top_autores = Autor.objects.annotate(
            libros_count=Count('libros')
        ).filter(libros_count__gt=0).order_by('-libros_count')[:5]
        
        # Distribución por nacionalidad
        nacionalidades = Autor.objects.values('nacionalidad').annotate(
            count=Count('id')
        ).order_by('-count')
        
        # Autores por rango de edad
        autores_por_edad = Autor.objects.annotate(
            edad_actual=ExtractYear('fecha_nacimiento')
        ).extra(
            select={
                'edad': 'EXTRACT(YEAR FROM AGE(NOW(), fecha_nacimiento))'
            }
        ).values('edad').annotate(count=Count('id'))
        
        return Response({
            'total_autores': total_autores,
            'autores_con_libros': autores_con_libros,
            'top_autores': AutorListSerializer(top_autores, many=True).data,
            'nacionalidades': list(nacionalidades),
            'autores_por_edad': list(autores_por_edad)
        })

    @action(detail=False, methods=['get'])
    def buscar_por_nombre(self, request):
        """Búsqueda avanzada por nombre"""
        query = request.query_params.get('q', '')
        if not query:
            return Response({'error': 'Parámetro de búsqueda requerido'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        # Búsqueda que incluye nombre completo
        autores = Autor.objects.annotate(
            nombre_completo=Concat('nombre', 'apellido', output_field=CharField())
        ).filter(
            Q(nombre__icontains=query) | 
            Q(apellido__icontains=query) |
            Q(nombre_completo__icontains=query)
        )
        
        serializer = self.get_serializer(autores, many=True)
        return Response(serializer.data)


class LibroViewSet(viewsets.ModelViewSet):
    """ViewSet para el modelo Libro"""
    queryset = Libro.objects.all()
    serializer_class = LibroSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = LibroFilter
    search_fields = ['titulo', 'isbn', 'editorial', 'autores__nombre', 'autores__apellido']
    ordering_fields = ['titulo', 'fecha_publicacion', 'precio', 'stock']
    ordering = ['titulo']

    def get_serializer_class(self):
        if self.action == 'list':
            return LibroListSerializer
        return LibroSerializer

    def get_queryset(self):
        return Libro.objects.prefetch_related('autores').select_related()

    @action(detail=False, methods=['get'])
    def estadisticas(self, request):
        """Estadísticas generales de libros"""
        total_libros = Libro.objects.count()
        libros_activos = Libro.objects.filter(activo=True).count()
        
        # Promedio de páginas por género
        paginas_por_genero = Libro.objects.values('genero').annotate(
            promedio_paginas=Avg('numero_paginas'),
            total_libros=Count('id')
        ).order_by('-total_libros')
        
        # Precio promedio por género
        precio_por_genero = Libro.objects.values('genero').annotate(
            precio_promedio=Avg('precio'),
            precio_min=Min('precio'),
            precio_max=Max('precio')
        ).order_by('-precio_promedio')
        
        # Libros por año de publicación
        libros_por_ano = Libro.objects.annotate(
            ano_publicacion=ExtractYear('fecha_publicacion')
        ).values('ano_publicacion').annotate(
            count=Count('id')
        ).order_by('-ano_publicacion')
        
        # Stock bajo (menos de 5 unidades)
        stock_bajo = Libro.objects.filter(
            stock__lt=5, 
            activo=True
        ).count()
        
        return Response({
            'total_libros': total_libros,
            'libros_activos': libros_activos,
            'stock_bajo': stock_bajo,
            'paginas_por_genero': list(paginas_por_genero),
            'precio_por_genero': list(precio_por_genero),
            'libros_por_ano': list(libros_por_ano)
        })

    @action(detail=False, methods=['get'])
    def nuevos(self, request):
        """Libros publicados en los últimos 2 años"""
        from django.utils import timezone
        from datetime import timedelta
        
        dos_anos_atras = timezone.now().date() - timedelta(days=730)
        libros_nuevos = Libro.objects.filter(
            fecha_publicacion__gte=dos_anos_atras,
            activo=True
        ).order_by('-fecha_publicacion')
        
        serializer = self.get_serializer(libros_nuevos, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def sin_stock(self, request):
        """Libros sin stock disponible"""
        libros_sin_stock = Libro.objects.filter(
            stock=0,
            activo=True
        ).order_by('titulo')
        
        serializer = self.get_serializer(libros_sin_stock, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def por_autor(self, request):
        """Libros agrupados por autor"""
        autor_id = request.query_params.get('autor_id')
        if not autor_id:
            return Response({'error': 'autor_id requerido'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        try:
            autor = Autor.objects.get(id=autor_id)
            libros = autor.libros.filter(activo=True).order_by('-fecha_publicacion')
            serializer = self.get_serializer(libros, many=True)
            
            return Response({
                'autor': AutorSerializer(autor).data,
                'libros': serializer.data,
                'total_libros': libros.count()
            })
        except Autor.DoesNotExist:
            return Response({'error': 'Autor no encontrado'}, 
                          status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['get'])
    def busqueda_avanzada(self, request):
        """Búsqueda avanzada con múltiples criterios"""
        titulo = request.query_params.get('titulo', '')
        genero = request.query_params.get('genero', '')
        autor_nombre = request.query_params.get('autor', '')
        precio_min = request.query_params.get('precio_min')
        precio_max = request.query_params.get('precio_max')
        ano_desde = request.query_params.get('ano_desde')
        ano_hasta = request.query_params.get('ano_hasta')
        
        queryset = Libro.objects.filter(activo=True)
        
        if titulo:
            queryset = queryset.filter(titulo__icontains=titulo)
        
        if genero:
            queryset = queryset.filter(genero=genero)
        
        if autor_nombre:
            queryset = queryset.filter(
                Q(autores__nombre__icontains=autor_nombre) |
                Q(autores__apellido__icontains=autor_nombre)
            )
        
        if precio_min:
            queryset = queryset.filter(precio__gte=precio_min)
        
        if precio_max:
            queryset = queryset.filter(precio__lte=precio_max)
        
        if ano_desde:
            queryset = queryset.filter(fecha_publicacion__year__gte=ano_desde)
        
        if ano_hasta:
            queryset = queryset.filter(fecha_publicacion__year__lte=ano_hasta)
        
        # Aplicar ordenamiento
        orden = request.query_params.get('orden', 'titulo')
        if orden in ['titulo', 'fecha_publicacion', 'precio', '-titulo', '-fecha_publicacion', '-precio']:
            queryset = queryset.order_by(orden)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'resultados': serializer.data,
            'total': queryset.count(),
            'filtros_aplicados': {
                'titulo': titulo,
                'genero': genero,
                'autor': autor_nombre,
                'precio_min': precio_min,
                'precio_max': precio_max,
                'ano_desde': ano_desde,
                'ano_hasta': ano_hasta
            }
        })