set -e

echo "Iniciando despliegue..."

# Colores
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

print_message() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Verificar dependencias
if ! command -v docker &> /dev/null; then
    print_error "Docker no está instalado"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    print_error "Docker Compose no está instalado"
    exit 1
fi

# Preparar directorios
print_message "Preparando directorios..."
mkdir -p staticfiles media/portadas

# Detener contenedores existentes
print_message "Deteniendo contenedores..."
docker-compose down --remove-orphans

# Construir e iniciar
print_message "Construyendo imágenes..."
docker-compose build --no-cache

print_message "Iniciando servicios..."
docker-compose up -d

print_message "Esperando base de datos..."
sleep 30

# Configurar aplicación
print_message "Ejecutando migraciones..."
docker-compose exec web python manage.py migrate

print_message "Cargando datos iniciales..."
docker-compose exec web python manage.py cargar_datos_iniciales

print_message "Recopilando archivos estáticos..."
docker-compose exec web python manage.py collectstatic --noinput

# Verificar estado
if docker-compose ps | grep -q "Up"; then
    print_message "Despliegue completado exitosamente"
    echo ""
    echo "Admin: http://localhost:8000/admin/"
    echo "Usuario: admin | Contraseña: admin123"
else
    print_error "Error en servicios. Ver: docker-compose logs"
    exit 1
fi
