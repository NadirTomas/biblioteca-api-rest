from django.contrib import admin
from django.utils.html import format_html
from .models import Autor, Libro


@admin.register(Autor)
class AutorAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'apellido', 'nacionalidad', 'fecha_nacimiento', 'edad_display', 'libros_count']
    list_filter = ['nacionalidad', 'fecha_nacimiento']
    search_fields = ['nombre', 'apellido', 'nacionalidad']
    ordering = ['apellido', 'nombre']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion', 'edad_display']
    
    fieldsets = (
        ('Información Personal', {
            'fields': ('nombre', 'apellido', 'fecha_nacimiento', 'nacionalidad')
        }),
        ('Biografía', {
            'fields': ('biografia',),
            'classes': ('wide',)
        }),
        ('Metadatos', {
            'fields': ('fecha_creacion', 'fecha_actualizacion', 'edad_display'),
            'classes': ('collapse',)
        }),
    )

    def edad_display(self, obj):
        if obj.edad:
            return f"{obj.edad} años"
        return "No especificada"
    edad_display.short_description = "Edad"

    def libros_count(self, obj):
        count = obj.libros.count()
        return format_html(
            '<span style="color: {};">{}</span>',
            'green' if count > 0 else 'red',
            f"{count} libro{'s' if count != 1 else ''}"
        )
    libros_count.short_description = "Libros Publicados"


class LibroAutorInline(admin.TabularInline):
    model = Libro.autores.through
    extra = 1
    verbose_name = "Autor"
    verbose_name_plural = "Autores"


@admin.register(Libro)
class LibroAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'autores_display', 'genero', 'editorial', 'fecha_publicacion', 'stock', 'precio', 'activo']
    list_filter = ['genero', 'editorial', 'fecha_publicacion', 'activo', 'autores']
    search_fields = ['titulo', 'isbn', 'editorial', 'autores__nombre', 'autores__apellido']
    ordering = ['titulo']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion', 'es_nuevo_display']
    filter_horizontal = ['autores']
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('titulo', 'isbn', 'genero', 'editorial')
        }),
        ('Detalles de Publicación', {
            'fields': ('fecha_publicacion', 'numero_paginas', 'precio')
        }),
        ('Contenido', {
            'fields': ('descripcion', 'portada'),
            'classes': ('wide',)
        }),
        ('Inventario', {
            'fields': ('stock', 'activo')
        }),
        ('Autores', {
            'fields': ('autores',)
        }),
        ('Metadatos', {
            'fields': ('fecha_creacion', 'fecha_actualizacion', 'es_nuevo_display'),
            'classes': ('collapse',)
        }),
    )

    def autores_display(self, obj):
        autores = obj.autores.all()
        if autores:
            return ", ".join([f"{autor.nombre} {autor.apellido}" for autor in autores])
        return "Sin autores"
    autores_display.short_description = "Autores"

    def es_nuevo_display(self, obj):
        if obj.es_nuevo:
            return format_html('<span style="color: green;">✓ Nuevo</span>')
        return format_html('<span style="color: gray;">No es nuevo</span>')
    es_nuevo_display.short_description = "Estado"

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related('autores')

    actions = ['marcar_como_activo', 'marcar_como_inactivo', 'aumentar_stock']

    def marcar_como_activo(self, request, queryset):
        updated = queryset.update(activo=True)
        self.message_user(request, f'{updated} libros marcados como activos.')
    marcar_como_activo.short_description = "Marcar como activo"

    def marcar_como_inactivo(self, request, queryset):
        updated = queryset.update(activo=False)
        self.message_user(request, f'{updated} libros marcados como inactivos.')
    marcar_como_inactivo.short_description = "Marcar como inactivo"

    def aumentar_stock(self, request, queryset):
        for libro in queryset:
            libro.stock += 10
            libro.save()
        self.message_user(request, f'Stock aumentado en 10 unidades para {queryset.count()} libros.')
    aumentar_stock.short_description = "Aumentar stock (+10)"