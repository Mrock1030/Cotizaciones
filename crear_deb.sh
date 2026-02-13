#!/bin/bash

# Configuración
APP_NAME="mcp-cotizaciones"
VERSION="1.0.0"
ARCH="all"
BUILD_DIR="build_deb"
PKG_DIR="$BUILD_DIR/$APP_NAME-$VERSION"

echo "📦 Creando paquete Debian para $APP_NAME v$VERSION..."

# Limpiar build anterior
rm -rf "$BUILD_DIR"
mkdir -p "$PKG_DIR/DEBIAN"
mkdir -p "$PKG_DIR/opt/$APP_NAME"
mkdir -p "$PKG_DIR/usr/share/applications"
mkdir -p "$PKG_DIR/usr/bin"

# 1. Copiar archivos de la aplicación
echo "📂 Copiando archivos fuente..."
cp -r core ui utils assets main.py requirements.txt cotizaciones.bin "$PKG_DIR/opt/$APP_NAME/"

# Asegurar permisos
chmod +x "$PKG_DIR/opt/$APP_NAME/cotizaciones.bin"

# 2. Crear enlace simbólico en /usr/bin
ln -s "/opt/$APP_NAME/cotizaciones.bin" "$PKG_DIR/usr/bin/$APP_NAME"

# 3. Copiar archivo .desktop
if [ -f "assets/cotizaciones.desktop" ]; then
    cp "assets/cotizaciones.desktop" "$PKG_DIR/usr/share/applications/$APP_NAME.desktop"
else
    echo "⚠️ Advertencia: No se encontró assets/cotizaciones.desktop"
fi

# 4. Crear archivo de control
echo "📝 Generando archivo de control..."
cat > "$PKG_DIR/DEBIAN/control" << EOF
Package: $APP_NAME
Version: $VERSION
Section: utils
Priority: optional
Architecture: $ARCH
Depends: python3, python3-tk, python3-venv
Maintainer: Tu Nombre <tu@email.com>
Description: Sistema de Cotizaciones y Búsqueda Avanzada
 Herramienta profesional para buscar y analizar cotizaciones en Excel.
 Incluye filtros avanzados, gráficos y exportación.
EOF

# 5. Construir el paquete
echo "🔨 Construyendo .deb..."
dpkg-deb --build "$PKG_DIR"

# Mover el resultado
mv "$BUILD_DIR/$APP_NAME-$VERSION.deb" .

echo "✅ Paquete creado exitosamente: $APP_NAME-$VERSION.deb"
echo "   Instalar con: sudo dpkg -i $APP_NAME-$VERSION.deb"

# Limpiar
rm -rf "$BUILD_DIR"