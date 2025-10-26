from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


class Autor(models.Model):
    """Modelo para representar un autor de libros"""
    nombre = models.CharField(max_length=100, verbose_name="Nombre")
    apellido = models.CharField(max_length=100, verbose_name="Apellido")
    fecha_nacimiento = models.DateField(verbose_name="Fecha de Nacimiento", null=True, blank=True)
    nacionalidad = models.CharField(max_length=50, verbose_name="Nacionalidad", null=True, blank=True)
    biografia = models.TextField(verbose_name="Biografía", null=True, blank=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    fecha_actualizacion = models.DateTimeField(auto_now=True, verbose_name="Fecha de Actualización")

    class Meta:
        verbose_name = "Autor"
        verbose_name_plural = "Autores"
        ordering = ['apellido', 'nombre']
        unique_together = ['nombre', 'apellido']

    def __str__(self):
        return f"{self.nombre} {self.apellido}"

    @property
    def nombre_completo(self):
        return f"{self.nombre} {self.apellido}"

    @property
    def edad(self):
        if self.fecha_nacimiento:
            today = timezone.now().date()
            return today.year - self.fecha_nacimiento.year - (
                (today.month, today.day) < (self.fecha_nacimiento.month, self.fecha_nacimiento.day)
            )
        return None


class Libro(models.Model):
    """Modelo para representar un libro"""
    GENERO_CHOICES = [
        ('ficcion', 'Ficción'),
        ('no_ficcion', 'No Ficción'),
        ('ciencia', 'Ciencia'),
        ('historia', 'Historia'),
        ('biografia', 'Biografía'),
        ('poesia', 'Poesía'),
        ('teatro', 'Teatro'),
        ('ensayo', 'Ensayo'),
        ('infantil', 'Infantil'),
        ('juvenil', 'Juvenil'),
        ('otros', 'Otros'),
    ]

    titulo = models.CharField(max_length=200, verbose_name="Título")
    autores = models.ManyToManyField(Autor, related_name='libros', verbose_name="Autores")
    isbn = models.CharField(max_length=13, unique=True, verbose_name="ISBN", null=True, blank=True)
    genero = models.CharField(max_length=20, choices=GENERO_CHOICES, verbose_name="Género", default='otros')
    editorial = models.CharField(max_length=100, verbose_name="Editorial", null=True, blank=True)
    fecha_publicacion = models.DateField(verbose_name="Fecha de Publicación", null=True, blank=True)
    numero_paginas = models.PositiveIntegerField(verbose_name="Número de Páginas", null=True, blank=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Precio", null=True, blank=True)
    descripcion = models.TextField(verbose_name="Descripción", null=True, blank=True)
    portada = models.ImageField(upload_to='portadas/', verbose_name="Portada", null=True, blank=True)
    stock = models.PositiveIntegerField(default=0, verbose_name="Stock Disponible")
    activo = models.BooleanField(default=True, verbose_name="Activo")
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    fecha_actualizacion = models.DateTimeField(auto_now=True, verbose_name="Fecha de Actualización")

    class Meta:
        verbose_name = "Libro"
        verbose_name_plural = "Libros"
        ordering = ['titulo']
        indexes = [
            models.Index(fields=['titulo']),
            models.Index(fields=['genero']),
            models.Index(fields=['fecha_publicacion']),
        ]

    def __str__(self):
        return self.titulo

    @property
    def autores_nombres(self):
        return ", ".join([autor.nombre_completo for autor in self.autores.all()])

    @property
    def es_nuevo(self):
        """Determina si el libro fue publicado en los últimos 2 años"""
        if self.fecha_publicacion:
            today = timezone.now().date()
            return (today - self.fecha_publicacion).days <= 730
        return False

    def tiene_stock(self):
        """Verifica si el libro tiene stock disponible"""
        return self.stock > 0