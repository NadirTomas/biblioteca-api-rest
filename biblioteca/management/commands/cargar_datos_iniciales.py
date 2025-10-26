from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from biblioteca.models import Autor, Libro
from datetime import date


class Command(BaseCommand):
    help = 'Carga datos iniciales de prueba para la biblioteca'

    def add_arguments(self, parser):
        parser.add_argument(
            '--force',
            action='store_true',
            help='Forzar la carga de datos incluso si ya existen',
        )

    def handle(self, *args, **options):
        force = options['force']
        
        # Verificar si ya existen datos
        if not force and (Autor.objects.exists() or Libro.objects.exists()):
            self.stdout.write(
                self.style.WARNING('Los datos ya existen. Usa --force para sobrescribir.')
            )
            return

        # Limpiar datos existentes si se usa --force
        if force:
            self.stdout.write('Limpiando datos existentes...')
            Libro.objects.all().delete()
            Autor.objects.all().delete()
            User.objects.filter(is_superuser=True).delete()

        # Crear superusuario si no existe
        if not User.objects.filter(is_superuser=True).exists():
            self.stdout.write('Creando superusuario...')
            User.objects.create_superuser(
                username='admin',
                email='admin@biblioteca.com',
                password='admin123'
            )
            self.stdout.write(
                self.style.SUCCESS('Superusuario creado: admin/admin123')
            )

        # Crear autores
        self.stdout.write('Creando autores...')
        
        autores_data = [
            {
                'nombre': 'Gabriel',
                'apellido': 'García Márquez',
                'fecha_nacimiento': date(1927, 3, 6),
                'nacionalidad': 'Colombiana',
                'biografia': 'Escritor, guionista, editor y periodista colombiano. Premio Nobel de Literatura en 1982.'
            },
            {
                'nombre': 'Jorge Luis',
                'apellido': 'Borges',
                'fecha_nacimiento': date(1899, 8, 24),
                'nacionalidad': 'Argentina',
                'biografia': 'Escritor, poeta, ensayista y traductor argentino, una de las figuras clave de la literatura en español del siglo XX.'
            },
            {
                'nombre': 'Isabel',
                'apellido': 'Allende',
                'fecha_nacimiento': date(1942, 8, 2),
                'nacionalidad': 'Chilena',
                'biografia': 'Escritora chilena, considerada una de las autoras más leídas del mundo.'
            },
            {
                'nombre': 'Mario',
                'apellido': 'Vargas Llosa',
                'fecha_nacimiento': date(1936, 3, 28),
                'nacionalidad': 'Peruana',
                'biografia': 'Escritor peruano, Premio Nobel de Literatura en 2010.'
            },
            {
                'nombre': 'Julio',
                'apellido': 'Cortázar',
                'fecha_nacimiento': date(1914, 8, 26),
                'nacionalidad': 'Argentina',
                'biografia': 'Escritor, traductor e intelectual argentino, considerado uno de los autores más innovadores y originales de su tiempo.'
            }
        ]

        autores = []
        for autor_data in autores_data:
            autor, created = Autor.objects.get_or_create(
                nombre=autor_data['nombre'],
                apellido=autor_data['apellido'],
                defaults=autor_data
            )
            autores.append(autor)
            if created:
                self.stdout.write(f'  ✓ Creado: {autor.nombre_completo}')

        # Crear libros
        self.stdout.write('Creando libros...')
        
        libros_data = [
            {
                'titulo': 'Cien años de soledad',
                'isbn': '9788437604947',
                'genero': 'ficcion',
                'editorial': 'Editorial Sudamericana',
                'fecha_publicacion': date(1967, 6, 5),
                'numero_paginas': 471,
                'precio': 25.99,
                'descripcion': 'Una obra maestra de la literatura latinoamericana que narra la historia de la familia Buendía a lo largo de siete generaciones.',
                'stock': 15,
                'autores': ['Gabriel García Márquez']
            },
            {
                'titulo': 'El amor en los tiempos del cólera',
                'isbn': '9788437604954',
                'genero': 'ficcion',
                'editorial': 'Editorial Sudamericana',
                'fecha_publicacion': date(1985, 1, 1),
                'numero_paginas': 464,
                'precio': 22.50,
                'descripcion': 'Una historia de amor que atraviesa décadas, desde la juventud hasta la vejez de sus protagonistas.',
                'stock': 8,
                'autores': ['Gabriel García Márquez']
            },
            {
                'titulo': 'Ficciones',
                'isbn': '9788420636865',
                'genero': 'ficcion',
                'editorial': 'Alianza Editorial',
                'fecha_publicacion': date(1944, 1, 1),
                'numero_paginas': 192,
                'precio': 18.75,
                'descripcion': 'Colección de cuentos que incluye algunas de las obras más famosas de Borges.',
                'stock': 12,
                'autores': ['Jorge Luis Borges']
            },
            {
                'titulo': 'La casa de los espíritus',
                'isbn': '9788401337208',
                'genero': 'ficcion',
                'editorial': 'Plaza & Janés',
                'fecha_publicacion': date(1982, 1, 1),
                'numero_paginas': 432,
                'precio': 24.99,
                'descripcion': 'La primera novela de Isabel Allende, una saga familiar que abarca cuatro generaciones de mujeres.',
                'stock': 6,
                'autores': ['Isabel Allende']
            },
            {
                'titulo': 'La ciudad y los perros',
                'isbn': '9788420471839',
                'genero': 'ficcion',
                'editorial': 'Alfaguara',
                'fecha_publicacion': date(1963, 1, 1),
                'numero_paginas': 320,
                'precio': 20.99,
                'descripcion': 'Primera novela de Vargas Llosa, ambientada en el Colegio Militar Leoncio Prado de Lima.',
                'stock': 10,
                'autores': ['Mario Vargas Llosa']
            },
            {
                'titulo': 'Rayuela',
                'isbn': '9788420431406',
                'genero': 'ficcion',
                'editorial': 'Alfaguara',
                'fecha_publicacion': date(1963, 6, 28),
                'numero_paginas': 736,
                'precio': 28.50,
                'descripcion': 'Novela experimental que puede leerse de forma tradicional o siguiendo un orden específico.',
                'stock': 7,
                'autores': ['Julio Cortázar']
            },
            {
                'titulo': 'El Aleph',
                'isbn': '9788420636872',
                'genero': 'ficcion',
                'editorial': 'Alianza Editorial',
                'fecha_publicacion': date(1949, 1, 1),
                'numero_paginas': 160,
                'precio': 16.99,
                'descripcion': 'Colección de cuentos que incluye el famoso relato "El Aleph".',
                'stock': 9,
                'autores': ['Jorge Luis Borges']
            },
            {
                'titulo': 'Eva Luna',
                'isbn': '9788401337215',
                'genero': 'ficcion',
                'editorial': 'Plaza & Janés',
                'fecha_publicacion': date(1987, 1, 1),
                'numero_paginas': 320,
                'precio': 23.99,
                'descripcion': 'Historia de una mujer que cuenta historias, ambientada en un país latinoamericano no especificado.',
                'stock': 5,
                'autores': ['Isabel Allende']
            }
        ]

        for libro_data in libros_data:
            autores_nombres = libro_data.pop('autores')
            libro, created = Libro.objects.get_or_create(
                titulo=libro_data['titulo'],
                defaults=libro_data
            )
            
            if created:
                # Asignar autores
                for autor_nombre in autores_nombres:
                    try:
                        # Buscar por nombre completo usando el método __str__
                        autor = Autor.objects.get(id__in=[a.id for a in Autor.objects.all() if str(a) == autor_nombre])
                        libro.autores.add(autor)
                    except (Autor.DoesNotExist, ValueError):
                        self.stdout.write(
                            self.style.WARNING(f'Autor no encontrado: {autor_nombre}')
                        )
                
                self.stdout.write(f'  ✓ Creado: {libro.titulo}')

        # Mostrar resumen
        self.stdout.write('\n' + '='*50)
        self.stdout.write(
            self.style.SUCCESS('Datos iniciales cargados exitosamente!')
        )
        self.stdout.write(f' Autores: {Autor.objects.count()}')
        self.stdout.write(f' Libros: {Libro.objects.count()}')
        self.stdout.write(f' Superusuarios: {User.objects.filter(is_superuser=True).count()}')
        self.stdout.write('\n Accede a la aplicación en:')
        self.stdout.write('   - Admin: http://localhost:8000/admin/')
        self.stdout.write('   - Usuario: admin')
        self.stdout.write('   - Contraseña: admin123')
        self.stdout.write('='*50)