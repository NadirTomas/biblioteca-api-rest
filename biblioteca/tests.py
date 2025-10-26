from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework import status
from django.utils import timezone
from datetime import date, timedelta
from .models import Autor, Libro
from .serializers import AutorSerializer, LibroSerializer


class AutorModelTest(TestCase):
    """Tests para el modelo Autor"""
    
    def setUp(self):
        self.autor = Autor.objects.create(
            nombre='Gabriel',
            apellido='García Márquez',
            fecha_nacimiento=date(1927, 3, 6),
            nacionalidad='Colombiana',
            biografia='Escritor colombiano'
        )

    def test_autor_creation(self):
        """Test creación de autor"""
        self.assertEqual(self.autor.nombre, 'Gabriel')
        self.assertEqual(self.autor.apellido, 'García Márquez')
        self.assertEqual(self.autor.nacionalidad, 'Colombiana')

    def test_nombre_completo_property(self):
        """Test propiedad nombre_completo"""
        self.assertEqual(self.autor.nombre_completo, 'Gabriel García Márquez')

    def test_edad_property(self):
        """Test cálculo de edad"""
        edad_esperada = timezone.now().year - 1927
        self.assertEqual(self.autor.edad, edad_esperada)

    def test_str_representation(self):
        """Test representación string del modelo"""
        self.assertEqual(str(self.autor), 'Gabriel García Márquez')


class LibroModelTest(TestCase):
    """Tests para el modelo Libro"""
    
    def setUp(self):
        self.autor = Autor.objects.create(
            nombre='Gabriel',
            apellido='García Márquez',
            nacionalidad='Colombiana'
        )
        self.libro = Libro.objects.create(
            titulo='Cien años de soledad',
            isbn='9780307474728',
            genero='ficcion',
            editorial='Editorial Sudamericana',
            fecha_publicacion=date(1967, 5, 30),
            numero_paginas=471,
            precio=15.99,
            stock=25
        )
        self.libro.autores.add(self.autor)

    def test_libro_creation(self):
        """Test creación de libro"""
        self.assertEqual(self.libro.titulo, 'Cien años de soledad')
        self.assertEqual(self.libro.genero, 'ficcion')
        self.assertEqual(self.libro.stock, 25)

    def test_autores_nombres_property(self):
        """Test propiedad autores_nombres"""
        self.assertEqual(self.libro.autores_nombres, 'Gabriel García Márquez')

    def test_es_nuevo_property(self):
        """Test propiedad es_nuevo"""
        # Libro de 1967 no es nuevo
        self.assertFalse(self.libro.es_nuevo)

    def test_tiene_stock_method(self):
        """Test método tiene_stock"""
        self.assertTrue(self.libro.tiene_stock())
        self.libro.stock = 0
        self.assertFalse(self.libro.tiene_stock())

    def test_str_representation(self):
        """Test representación string del modelo"""
        self.assertEqual(str(self.libro), 'Cien años de soledad')


class AutorAPITest(APITestCase):
    """Tests para la API de Autores"""
    
    def setUp(self):
        self.autor = Autor.objects.create(
            nombre='Gabriel',
            apellido='García Márquez',
            fecha_nacimiento=date(1927, 3, 6),
            nacionalidad='Colombiana',
            biografia='Escritor colombiano'
        )
        self.libro = Libro.objects.create(
            titulo='Cien años de soledad',
            genero='ficcion',
            stock=25
        )
        self.libro.autores.add(self.autor)

    def test_list_autores(self):
        """Test listado de autores"""
        url = reverse('autor-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_retrieve_autor(self):
        """Test obtener autor específico"""
        url = reverse('autor-detail', kwargs={'pk': self.autor.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['nombre'], 'Gabriel')

    def test_create_autor(self):
        """Test creación de autor"""
        url = reverse('autor-list')
        data = {
            'nombre': 'Jorge Luis',
            'apellido': 'Borges',
            'fecha_nacimiento': '1899-08-24',
            'nacionalidad': 'Argentina',
            'biografia': 'Escritor argentino'
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Autor.objects.count(), 2)

    def test_update_autor(self):
        """Test actualización de autor"""
        url = reverse('autor-detail', kwargs={'pk': self.autor.pk})
        data = {'nombre': 'Gabriel José'}
        response = self.client.patch(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.autor.refresh_from_db()
        self.assertEqual(self.autor.nombre, 'Gabriel José')

    def test_delete_autor(self):
        """Test eliminación de autor"""
        url = reverse('autor-detail', kwargs={'pk': self.autor.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Autor.objects.count(), 0)

    def test_autor_libros_endpoint(self):
        """Test endpoint de libros de un autor"""
        url = reverse('autor-libros', kwargs={'pk': self.autor.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_autor_estadisticas_endpoint(self):
        """Test endpoint de estadísticas de autores"""
        url = reverse('autor-estadisticas')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('total_autores', response.data)


class LibroAPITest(APITestCase):
    """Tests para la API de Libros"""
    
    def setUp(self):
        self.autor = Autor.objects.create(
            nombre='Gabriel',
            apellido='García Márquez',
            nacionalidad='Colombiana'
        )
        self.libro = Libro.objects.create(
            titulo='Cien años de soledad',
            isbn='9780307474728',
            genero='ficcion',
            editorial='Editorial Sudamericana',
            fecha_publicacion=date(1967, 5, 30),
            numero_paginas=471,
            precio=15.99,
            stock=25
        )
        self.libro.autores.add(self.autor)

    def test_list_libros(self):
        """Test listado de libros"""
        url = reverse('libro-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

    def test_retrieve_libro(self):
        """Test obtener libro específico"""
        url = reverse('libro-detail', kwargs={'pk': self.libro.pk})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['titulo'], 'Cien años de soledad')

    def test_create_libro(self):
        """Test creación de libro"""
        url = reverse('libro-list')
        data = {
            'titulo': 'El amor en los tiempos del cólera',
            'isbn': '9780307387776',
            'genero': 'ficcion',
            'editorial': 'Editorial Sudamericana',
            'fecha_publicacion': '1985-01-01',
            'numero_paginas': 368,
            'precio': 14.99,
            'stock': 18,
            'autores_ids': [self.autor.id]
        }
        response = self.client.post(url, data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Libro.objects.count(), 2)

    def test_update_libro(self):
        """Test actualización de libro"""
        url = reverse('libro-detail', kwargs={'pk': self.libro.pk})
        data = {'precio': 20.99}
        response = self.client.patch(url, data)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.libro.refresh_from_db()
        from decimal import Decimal
        self.assertEqual(self.libro.precio, Decimal('20.99'))

    def test_delete_libro(self):
        """Test eliminación de libro"""
        url = reverse('libro-detail', kwargs={'pk': self.libro.pk})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Libro.objects.count(), 0)

    def test_libros_nuevos_endpoint(self):
        """Test endpoint de libros nuevos"""
        # Crear un libro reciente
        libro_nuevo = Libro.objects.create(
            titulo='Libro Nuevo',
            genero='ficcion',
            fecha_publicacion=date.today() - timedelta(days=100),
            stock=10
        )
        
        url = reverse('libro-nuevos')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_libros_sin_stock_endpoint(self):
        """Test endpoint de libros sin stock"""
        # Crear un libro sin stock
        libro_sin_stock = Libro.objects.create(
            titulo='Libro Sin Stock',
            genero='ficcion',
            stock=0
        )
        
        url = reverse('libro-sin-stock')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_libros_estadisticas_endpoint(self):
        """Test endpoint de estadísticas de libros"""
        url = reverse('libro-estadisticas')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('total_libros', response.data)

    def test_busqueda_avanzada_endpoint(self):
        """Test endpoint de búsqueda avanzada"""
        url = reverse('libro-busqueda-avanzada')
        response = self.client.get(url, {'titulo': 'Cien'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['resultados']), 1)


class SerializerTest(TestCase):
    """Tests para los serializers"""
    
    def setUp(self):
        self.autor = Autor.objects.create(
            nombre='Gabriel',
            apellido='García Márquez',
            fecha_nacimiento=date(1927, 3, 6),
            nacionalidad='Colombiana'
        )

    def test_autor_serializer(self):
        """Test serializer de Autor"""
        serializer = AutorSerializer(self.autor)
        data = serializer.data
        
        self.assertEqual(data['nombre'], 'Gabriel')
        self.assertEqual(data['apellido'], 'García Márquez')
        self.assertIn('edad', data)
        self.assertIn('nombre_completo', data)

    def test_autor_serializer_validation(self):
        """Test validación del serializer de Autor"""
        data = {
            'nombre': 'Test',
            'apellido': 'Autor',
            'fecha_nacimiento': '2030-01-01'  # Fecha futura
        }
        serializer = AutorSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('fecha_nacimiento', serializer.errors)


class IntegrationTest(TestCase):
    """Tests de integración"""
    
    def setUp(self):
        self.client = Client()
        
    def test_complete_workflow(self):
        """Test flujo completo: crear autor, crear libro, asociarlos"""
        # Crear autor
        autor_data = {
            'nombre': 'Test',
            'apellido': 'Autor',
            'nacionalidad': 'Test'
        }
        autor = Autor.objects.create(**autor_data)
        
        # Crear libro
        libro_data = {
            'titulo': 'Test Libro',
            'genero': 'ficcion',
            'stock': 10
        }
        libro = Libro.objects.create(**libro_data)
        libro.autores.add(autor)
        
        # Verificar asociación
        self.assertEqual(libro.autores.count(), 1)
        self.assertEqual(autor.libros.count(), 1)
        self.assertEqual(libro.autores.first(), autor)

    def test_admin_interface(self):
        """Test interfaz de administración"""
        # Crear superusuario
        User.objects.create_superuser(
            username='admin',
            email='admin@test.com',
            password='admin123'
        )
        
        # Login
        self.client.login(username='admin', password='admin123')
        
        # Verificar acceso a admin
        response = self.client.get('/admin/')
        self.assertEqual(response.status_code, 200)
        
        # Verificar acceso a modelos
        response = self.client.get('/admin/biblioteca/autor/')
        self.assertEqual(response.status_code, 200)
        
        response = self.client.get('/admin/biblioteca/libro/')
        self.assertEqual(response.status_code, 200)