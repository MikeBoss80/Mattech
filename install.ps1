# Script de Instalación Rápida - MatTech
# Ejecutar: .\install.ps1

Write-Host "🚀 Instalando MatTech Platform..." -ForegroundColor Green
Write-Host ""

# Verificar que estamos en el directorio correcto
if (-not (Test-Path "manage.py")) {
    Write-Host "❌ Error: No se encontró manage.py. Asegúrate de estar en la raíz del proyecto." -ForegroundColor Red
    exit 1
}

# Verificar que el venv existe
if (-not (Test-Path "venv")) {
    Write-Host "⚠️  No se encontró el entorno virtual. Creándolo..." -ForegroundColor Yellow
    python -m venv venv
    Write-Host "✅ Entorno virtual creado" -ForegroundColor Green
}

# Activar el entorno virtual
Write-Host "📦 Activando entorno virtual..." -ForegroundColor Cyan
& "venv\Scripts\Activate.ps1"

# Actualizar pip
Write-Host "📦 Actualizando pip..." -ForegroundColor Cyan
python -m pip install --upgrade pip

# Instalar dependencias esenciales primero
Write-Host ""
Write-Host "📦 Instalando dependencias esenciales..." -ForegroundColor Cyan
pip install -r requirements/essential.txt

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Error al instalar dependencias esenciales" -ForegroundColor Red
    exit 1
}

Write-Host "✅ Dependencias esenciales instaladas" -ForegroundColor Green

# Verificar instalación de Django
Write-Host ""
Write-Host "🔍 Verificando instalación..." -ForegroundColor Cyan
python -c "import django; print(f'✅ Django {django.get_version()} instalado correctamente')"

# Crear archivo .env si no existe
if (-not (Test-Path ".env")) {
    Write-Host ""
    Write-Host "📝 Creando archivo .env desde .env.example..." -ForegroundColor Cyan
    Copy-Item ".env.example" ".env"
    Write-Host "✅ Archivo .env creado. Edítalo con tu configuración." -ForegroundColor Green
}

# Verificar configuración de Django
Write-Host ""
Write-Host "🔍 Verificando configuración de Django..." -ForegroundColor Cyan
python manage.py check --deploy

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "✅ ¡Instalación completada exitosamente!" -ForegroundColor Green
    Write-Host ""
    Write-Host "📋 Próximos pasos:" -ForegroundColor Cyan
    Write-Host "  1. Edita el archivo .env con tu configuración" -ForegroundColor White
    Write-Host "  2. Ejecuta: python manage.py migrate" -ForegroundColor White
    Write-Host "  3. Ejecuta: python manage.py createsuperuser" -ForegroundColor White
    Write-Host "  4. Ejecuta: python manage.py runserver" -ForegroundColor White
    Write-Host ""
} else {
    Write-Host ""
    Write-Host "⚠️  Instalación completada con advertencias." -ForegroundColor Yellow
    Write-Host "   Revisa los errores anteriores y configura tu .env" -ForegroundColor Yellow
}
