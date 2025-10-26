import django_filters
from django.db.models import Q, Count
from .models import Libro, Autor


class LibroFilter(django_filters.FilterSet):
    """Filtros para el modelo Libro"""
    titulo = django_filters.CharFilter(lookup_expr='icontains')
    genero = django_filters.ChoiceFilter(choices=Libro.GENERO_CHOICES)
    editorial = django_filters.CharFilter(lookup_expr='icontains')
    precio_min = django_filters.NumberFilter(field_name='precio', lookup_expr='gte')
    precio_max = django_filters.NumberFilter(field_name='precio', lookup_expr='lte')
    stock_min = django_filters.NumberFilter(field_name='stock', lookup_expr='gte')
    stock_max = django_filters.NumberFilter(field_name='stock', lookup_expr='lte')
    activo = django_filters.BooleanFilter()
    tiene_stock = django_filters.BooleanFilter(method='filter_tiene_stock')
    es_nuevo = django_filters.BooleanFilter(method='filter_es_nuevo')
    autor_nombre = django_filters.CharFilter(method='filter_por_autor')
    ano_publicacion = django_filters.NumberFilter(field_name='fecha_publicacion__year')
    ano_desde = django_filters.NumberFilter(field_name='fecha_publicacion__year', lookup_expr='gte')
    ano_hasta = django_filters.NumberFilter(field_name='fecha_publicacion__year', lookup_expr='lte')

    class Meta:
        model = Libro
        fields = ['titulo', 'genero', 'editorial', 'precio_min', 'precio_max', 
                 'stock_min', 'stock_max', 'activo', 'tiene_stock', 'es_nuevo',
                 'autor_nombre', 'ano_publicacion', 'ano_desde', 'ano_hasta']

    def filter_tiene_stock(self, queryset, name, value):
        """Filtrar libros que tienen stock disponible"""
        if value:
            return queryset.filter(stock__gt=0)
        return queryset.filter(stock=0)

    def filter_es_nuevo(self, queryset, name, value):
        """Filtrar libros nuevos (publicados en los últimos 2 años)"""
        from django.utils import timezone
        from datetime import timedelta
        
        if value:
            dos_anos_atras = timezone.now().date() - timedelta(days=730)
            return queryset.filter(fecha_publicacion__gte=dos_anos_atras)
        return queryset

    def filter_por_autor(self, queryset, name, value):
        """Filtrar libros por nombre o apellido del autor"""
        if value:
            return queryset.filter(
                Q(autores__nombre__icontains=value) |
                Q(autores__apellido__icontains=value)
            )
        return queryset


class AutorFilter(django_filters.FilterSet):
    """Filtros para el modelo Autor"""
    nombre = django_filters.CharFilter(lookup_expr='icontains')
    apellido = django_filters.CharFilter(lookup_expr='icontains')
    nacionalidad = django_filters.CharFilter(lookup_expr='icontains')
    tiene_libros = django_filters.BooleanFilter(method='filter_tiene_libros')
    libros_count_min = django_filters.NumberFilter(method='filter_libros_count_min')
    libros_count_max = django_filters.NumberFilter(method='filter_libros_count_max')
    edad_min = django_filters.NumberFilter(method='filter_edad_min')
    edad_max = django_filters.NumberFilter(method='filter_edad_max')

    class Meta:
        model = Autor
        fields = ['nombre', 'apellido', 'nacionalidad', 'tiene_libros', 
                 'libros_count_min', 'libros_count_max', 'edad_min', 'edad_max']

    def filter_tiene_libros(self, queryset, name, value):
        """Filtrar autores que tienen libros publicados"""
        if value:
            return queryset.annotate(
                libros_count=Count('libros')
            ).filter(libros_count__gt=0)
        return queryset.annotate(
            libros_count=Count('libros')
        ).filter(libros_count=0)

    def filter_libros_count_min(self, queryset, name, value):
        """Filtrar autores con mínimo número de libros"""
        if value:
            return queryset.annotate(
                libros_count=Count('libros')
            ).filter(libros_count__gte=value)
        return queryset

    def filter_libros_count_max(self, queryset, name, value):
        """Filtrar autores con máximo número de libros"""
        if value:
            return queryset.annotate(
                libros_count=Count('libros')
            ).filter(libros_count__lte=value)
        return queryset

    def filter_edad_min(self, queryset, name, value):
        """Filtrar autores con edad mínima"""
        if value:
            from django.utils import timezone
            from datetime import date
            ano_limite = timezone.now().year - value
            return queryset.filter(fecha_nacimiento__year__lte=ano_limite)
        return queryset

    def filter_edad_max(self, queryset, name, value):
        """Filtrar autores con edad máxima"""
        if value:
            from django.utils import timezone
            from datetime import date
            ano_limite = timezone.now().year - value
            return queryset.filter(fecha_nacimiento__year__gte=ano_limite)
        return queryset
