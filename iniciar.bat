@echo off
echo ========================================
echo    BIBLIOTECA DIGITAL - INICIO RAPIDO
echo ========================================
echo.

echo Verificando Docker...
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERROR: Docker no esta instalado o no esta en el PATH
    echo Por favor instala Docker Desktop desde: https://www.docker.com/products/docker-desktop
    pause
    exit /b 1
)

echo Docker encontrado ✓
echo.

echo Iniciando la aplicacion...
echo Esto puede tomar unos minutos la primera vez...
echo.

docker-compose up --build

echo.
echo ========================================
echo    APLICACION INICIADA
echo ========================================
echo.
echo Accede a la aplicacion en:
echo   - Aplicacion: http://localhost:8000/
echo   - Admin: http://localhost:8000/admin/
echo.
echo Credenciales:
echo   - Usuario: admin
echo   - Contraseña: admin123
echo.
echo Para detener la aplicacion presiona Ctrl+C
echo.
pause
