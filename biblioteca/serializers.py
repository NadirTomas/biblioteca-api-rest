from rest_framework import serializers
from .models import Autor, Libro


class AutorSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Autor"""
    edad = serializers.ReadOnlyField()
    nombre_completo = serializers.ReadOnlyField()
    libros_count = serializers.SerializerMethodField()

    class Meta:
        model = Autor
        fields = [
            'id', 'nombre', 'apellido', 'fecha_nacimiento', 'nacionalidad',
            'biografia', 'edad', 'nombre_completo', 'libros_count',
            'fecha_creacion', 'fecha_actualizacion'
        ]
        read_only_fields = ['fecha_creacion', 'fecha_actualizacion']

    def get_libros_count(self, obj):
        return obj.libros.count()

    def validate_fecha_nacimiento(self, value):
        """Validar que la fecha de nacimiento no sea futura"""
        from django.utils import timezone
        if value and value > timezone.now().date():
            raise serializers.ValidationError("La fecha de nacimiento no puede ser futura.")
        return value


class LibroSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Libro"""
    autores_nombres = serializers.ReadOnlyField()
    es_nuevo = serializers.ReadOnlyField()
    tiene_stock = serializers.SerializerMethodField()
    autores = AutorSerializer(many=True, read_only=True)
    autores_ids = serializers.PrimaryKeyRelatedField(
        queryset=Autor.objects.all(),
        source='autores',
        many=True,
        write_only=True
    )

    class Meta:
        model = Libro
        fields = [
            'id', 'titulo', 'isbn', 'genero', 'editorial', 'fecha_publicacion',
            'numero_paginas', 'precio', 'descripcion', 'portada', 'stock',
            'activo', 'autores', 'autores_ids', 'autores_nombres', 'es_nuevo',
            'tiene_stock', 'fecha_creacion', 'fecha_actualizacion'
        ]
        read_only_fields = ['fecha_creacion', 'fecha_actualizacion']

    def get_tiene_stock(self, obj):
        return obj.tiene_stock()

    def validate_isbn(self, value):
        """Validar formato básico de ISBN"""
        if value:
            # Remover guiones y espacios
            isbn_clean = value.replace('-', '').replace(' ', '')
            if not isbn_clean.isdigit() or len(isbn_clean) not in [10, 13]:
                raise serializers.ValidationError(
                    "El ISBN debe tener 10 o 13 dígitos numéricos."
                )
        return value

    def validate_precio(self, value):
        """Validar que el precio sea positivo"""
        if value is not None and value < 0:
            raise serializers.ValidationError("El precio debe ser un valor positivo.")
        return value

    def validate_stock(self, value):
        """Validar que el stock no sea negativo"""
        if value < 0:
            raise serializers.ValidationError("El stock no puede ser negativo.")
        return value


class LibroListSerializer(serializers.ModelSerializer):
    """Serializer simplificado para listas de libros"""
    autores_nombres = serializers.ReadOnlyField()
    es_nuevo = serializers.ReadOnlyField()

    class Meta:
        model = Libro
        fields = [
            'id', 'titulo', 'genero', 'editorial', 'fecha_publicacion',
            'precio', 'stock', 'activo', 'autores_nombres', 'es_nuevo'
        ]


class AutorListSerializer(serializers.ModelSerializer):
    """Serializer simplificado para listas de autores"""
    nombre_completo = serializers.ReadOnlyField()
    libros_count = serializers.SerializerMethodField()

    class Meta:
        model = Autor
        fields = ['id', 'nombre', 'apellido', 'nacionalidad', 'nombre_completo', 'libros_count']

    def get_libros_count(self, obj):
        return obj.libros.count()
