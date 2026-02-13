# Maintainer: Tu Nombre <tu@email.com>
pkgname=mcp-cotizaciones
pkgver=1.0.0
pkgrel=1
pkgdesc="Sistema de Búsqueda y Cotizaciones Avanzado para Excel"
arch=('any')
url=""
license=('MIT')
depends=('python' 'tk' 'python-gobject')
optdepends=('python-pandas: Para mejor rendimiento' 
            'python-openpyxl: Para soporte xlsx'
            'python-ttkbootstrap: Tema visual (se instalará en venv si falta)')
source=("local://$pkgname-$pkgver.tar.gz") # Asume que tienes el tarball o copia local
md5sums=('SKIP')

# Nota: Este PKGBUILD está diseñado para copiar los archivos locales
# Para uso real, deberías apuntar 'source' a tu repo git o tarball

package() {
    # Directorios
    install -d "$pkgdir/opt/$pkgname"
    install -d "$pkgdir/usr/bin"
    install -d "$pkgdir/usr/share/applications"

    # Copiar código fuente (ajusta la ruta ../ si ejecutas makepkg desde dentro del proyecto)
    # Aquí asumimos que estás en la raíz del proyecto al empaquetar
    cp -r "$srcdir/../../core" "$pkgdir/opt/$pkgname/"
    cp -r "$srcdir/../../ui" "$pkgdir/opt/$pkgname/"
    cp -r "$srcdir/../../utils" "$pkgdir/opt/$pkgname/"
    cp -r "$srcdir/../../assets" "$pkgdir/opt/$pkgname/"
    install -m644 "$srcdir/../../main.py" "$pkgdir/opt/$pkgname/"
    install -m644 "$srcdir/../../requirements.txt" "$pkgdir/opt/$pkgname/"
    install -m755 "$srcdir/../../cotizaciones.bin" "$pkgdir/opt/$pkgname/"

    # Enlaces y Desktop
    ln -s "/opt/$pkgname/cotizaciones.bin" "$pkgdir/usr/bin/$pkgname"
    install -m644 "$srcdir/../../assets/cotizaciones.desktop" "$pkgdir/usr/share/applications/$pkgname.desktop"
}