#!/usr/bin/env bash
# Build the MI-R3G qBittorrent executable only. No router or firmware changes.
set -eEuo pipefail
umask 022
expected=4d97e23473eb6e178623cc8733a3a86b26ce6ba1d1d7afea8db8f0cb946ff671
if [[ ${1:-} == --verify ]]; then
    printf '%s  %s\n' "$expected" "${2:?Provide a binary}" | sha256sum -c -
    exit
fi
if ((EUID==0)); then echo 'Run without sudo'; exit 1; fi
seed=
case ${1:-} in
  --seed) seed=$(realpath -e "${2:?Provide a directory of source inputs}") ;;
  '') ;;
  *) echo 'Usage: bash build-qbt-mi.sh [--seed SOURCE_DIR | --verify BINARY]'; exit 2 ;;
esac
export PATH=/usr/local/bin:/usr/bin:/bin
export LC_ALL=C TZ=UTC SOURCE_DATE_EPOCH=1795483564 CCACHE_DISABLE=1 GIT_TERMINAL_PROMPT=0
unset CROSS_COMPILE CC CXX CFLAGS CXXFLAGS CPPFLAGS LDFLAGS CMAKE_PREFIX_PATH CMAKE_TOOLCHAIN_FILE PKG_CONFIG_PATH DESTDIR MAKEFLAGS CPATH LIBRARY_PATH PKG_CONFIG_LIBDIR PKG_CONFIG_SYSROOT_DIR
for tool in cmake ninja make perl git tar readelf python3 gcc g++ gzip bzip2 xz sha256sum pkg-config file patch; do
    command -v "$tool" >/dev/null || { echo "Missing tool: $tool"; exit 1; }
done
command -v curl >/dev/null || command -v wget >/dev/null || { echo 'Install curl or wget'; exit 1; }
[[ $(uname -sm) == 'Linux x86_64' ]] || { echo 'Requires Linux x86_64'; exit 1; }
[[ $(pwd -P) =~ ^/[a-zA-Z0-9._/-]*$ ]] || { echo 'Use a simple directory path without spaces'; exit 1; }
free=$(df -Pk . | awk 'END {print $4}')
echo "Free KiB: $free"
((free>=6291456)) || { echo 'Allow 6 GiB free for this build'; exit 4; }
run=$(mktemp -d "$(pwd -P)/qbt-clean-XXXXXX")
root="$run/inputs"
w="$run/target"
mkdir "$root" "$w"
echo "Build: $run"
log="$run/private-build.log"
echo "Log: $log"
exec 3>&1 >"$log" 2>&1
phase=setup
step() { phase=$1; echo "== $phase =="; echo "== $phase ==" >&3; }
trap 'rc=$?; echo "STOPPED $phase line $LINENO exit $rc. See $log" >&3; tail -n 12 "$log" >&3; exit "$rc"' ERR
fetch() {
    local file=$1 hash=$2 url temp
    shift 2
    temp="$root/$file.part"
    if [[ -n "$seed" && -f "$seed/$file" ]]; then
        cp "$seed/$file" "$temp"
    else
        for url in "$@"; do
            if command -v curl >/dev/null; then
                if curl -fsSL --proto '=https' --retry 2 --connect-timeout 30 -o "$temp" "$url"; then break; fi
            else
                if wget --https-only -nv --tries=3 -O "$temp" "$url"; then break; fi
            fi
        done
    fi
    echo "$hash  $temp" | sha256sum -c - || return 1
    mv "$temp" "$root/$file"
    echo "$hash  $file" >> "$run/sources.sha256"
    echo "Verified $file" >&3
}
checkout() {
    local name=$1 url=$2 ref=$3 commit=$4 repo="$root/$1"
    if [[ -n "$seed" ]] && git -C "$seed/$name" cat-file -e "$commit^{commit}" 2>/dev/null; then
        git clone --no-hardlinks --no-checkout "$seed/$name" "$repo"
        if ! git -C "$repo" cat-file -e "$commit^{commit}" 2>/dev/null; then
            git -C "$repo" fetch --depth 1 "$seed/$name" "$commit"
        fi
    else
        git init -q "$repo"
        git -C "$repo" remote add origin "$url"
        git -C "$repo" fetch --depth 1 origin "$commit" || git -C "$repo" fetch --depth 1 origin "$ref"
    fi
    git -C "$repo" checkout --detach "$commit"
    test "$(git -C "$repo" rev-parse HEAD)" = "$commit"
    echo "$commit  $name" >> "$run/commits.txt"
}
step Sources
cd "$root"
sdk="$root/mips32el--musl--stable-2025.08-1"
cross="$sdk/bin/mipsel-linux-"
lt="$root/libtorrent-2.1.3"
rev=87b77c039e98200e0e7625ddc5bdc55b44c7f2c1
qrev=f3cfbccd42dc07e7aa174b525f6d6dfd2d0595a0
fetch zlib-1.3.1.tar.gz 9a93b2b7dfdac77ceba5a558a580e74667dd6fede4585b91eefb60f03b72df23 https://zlib.net/fossils/zlib-1.3.1.tar.gz
fetch boost_1_86_0.tar.bz2 1bed88e40401b2cb7a1f76d4bab499e352fa4d0c5f31c0dbae64e24d34d7513b https://archives.boost.io/release/1.86.0/source/boost_1_86_0.tar.bz2
fetch openssl-3.5.10.tar.gz 809c73022dfbda5dc7c6c6908cb838d59cbbace61c02f4e6b5cbf0b3c456ca03 https://github.com/openssl/openssl/releases/download/openssl-3.5.10/openssl-3.5.10.tar.gz https://www.openssl.org/source/openssl-3.5.10.tar.gz
fetch qtbase-everywhere-src-6.6.3.tar.xz 0493fd0b380c4edf8872f011a7f26d245aa4cdd75b349904ef340a22dedf7462 https://download.qt.io/archive/qt/6.6/6.6.3/submodules/qtbase-everywhere-src-6.6.3.tar.xz
fetch mips32el--musl--stable-2025.08-1.tar.xz 12a5e2f50b94b5c619730914db380ce9679798fb3c7460a40d480f77bb50628f https://toolchains.bootlin.com/downloads/releases/toolchains/mips32el/tarballs/mips32el--musl--stable-2025.08-1.tar.xz
checkout qbittorrent-5.3.1-mi-en https://github.com/qbittorrent/qBittorrent.git release-5.3.1 "$qrev"
checkout libtorrent-2.1.3 https://github.com/arvidn/libtorrent.git v2.1.3 "$rev"
sub=$(git -C "$lt" rev-parse "$rev:deps/try_signal")
if [[ -n "$seed" ]] && git -C "$seed/libtorrent-2.1.3/deps/try_signal" cat-file -e "$sub^{commit}" 2>/dev/null; then
    git clone --no-hardlinks --no-checkout "$seed/libtorrent-2.1.3/deps/try_signal" "$lt/deps/try_signal"
    git -C "$lt/deps/try_signal" checkout --detach "$sub"
else
    git -C "$lt" remote set-url origin https://github.com/arvidn/libtorrent.git
    git -C "$lt" -c protocol.allow=never -c protocol.https.allow=always submodule update --init --depth 1 deps/try_signal
fi
test "$(git -C "$lt/deps/try_signal" rev-parse HEAD)" = "$sub"
echo "$sub  try_signal" >> "$run/commits.txt"
step SDK
mkdir "$sdk" zlib-1.3.1-src
tar -xJf "$sdk.tar.xz" -C "$sdk" --strip-components=1
(cd "$sdk" && ./relocate-sdk.sh)
test "$("${cross}gcc" -dumpmachine)" = mipsel-buildroot-linux-musl
test "$("${cross}gcc" -dumpfullversion)" = 14.3.0
tar -xzf zlib-1.3.1.tar.gz -C zlib-1.3.1-src --strip-components=1
step "Qt host tools"
tar -xJf qtbase-everywhere-src-6.6.3.tar.xz
mkdir qt-host-6.6.3
cd qt-host-6.6.3
../qtbase-everywhere-src-6.6.3/configure -opensource -confirm-license -release -developer-build -no-gui -no-widgets -nomake tests -nomake examples
cmake --build . --parallel 2
./libexec/moc -v
./libexec/rcc -v
check_paths() {
    python3 - "$1" "$HOME" <<'CHECK'
import sys
from pathlib import Path
data=Path(sys.argv[1]).read_bytes()
for p in (sys.argv[2]+'/', '/home/', '/root/'):
    if any(p.encode(enc) in data for enc in ('utf-8','utf-16le','utf-16be')):
        sys.exit('Local path found in '+sys.argv[1])
if b'compiler: mipsel-linux-gcc ' not in data:
    sys.exit('Expected OpenSSL compiler metadata missing in '+sys.argv[1])
CHECK
}
export PATH="$sdk/bin:/usr/local/bin:/usr/bin:/bin"
stage="$w/mips-deps"
p="$stage/usr"
qt="$w/qt-mips-tls-install"
step preflight
cd "$root"
df -h "$w"
for tool in cmake ninja make perl git tar readelf python3 "${cross}gcc" "${cross}g++" "${cross}strip"; do echo "Checking $tool"; command -v "$tool"; done
test "$("${cross}gcc" -dumpmachine)" = mipsel-buildroot-linux-musl
test -d qt-host-6.6.3/lib/cmake/Qt6CoreTools
test -f zlib-1.3.1-src/configure
atomic=$("${cross}gcc" -print-file-name=libatomic.a)
echo "217f9c1b880329a9c274d5ad4f1759cfd4d11fbad2dc9500ca5abeb306d039f2  $atomic" | sha256sum -c -
mkdir -p "$p/include" "$p/lib" "$w/qt-cross" "$w/openssl-build"
cd "$w"
export PKG_CONFIG_LIBDIR="$p/lib/pkgconfig"
export PKG_CONFIG_SYSROOT_DIR="$stage"
archive() {
  mkdir -p "$3"
  git -C "$1" archive --format=tar "$2" | tar -xf - -C "$3"
}
archive "$lt" "$rev" lt
sub=$(git -C "$lt" rev-parse "$rev:deps/try_signal")
archive "$lt/deps/try_signal" "$sub" lt/deps/try_signal
archive "$root/qbittorrent-5.3.1-mi-en" "$qrev" app
cat > qbt-mi-build.patch <<'PATCH'
--- a/cmake/Modules/CheckPackages.cmake
+++ b/cmake/Modules/CheckPackages.cmake
@@ -46,7 +46,7 @@
 find_package(Boost ${minBoostVersion} REQUIRED)
 find_package(OpenSSL ${minOpenSSLVersion} REQUIRED)
 find_package(ZLIB ${minZlibVersion} REQUIRED)
-find_package(Qt6 ${minQt6Version} REQUIRED COMPONENTS Core Network Sql Xml LinguistTools)
+find_package(Qt6 ${minQt6Version} REQUIRED COMPONENTS Core Network Sql Xml)
 if (Qt6_FOUND AND (Qt6_VERSION VERSION_GREATER_EQUAL 6.10))
     find_package(Qt6 ${minQt6Version} REQUIRED COMPONENTS CorePrivate)
 endif()
--- a/src/app/CMakeLists.txt
+++ b/src/app/CMakeLists.txt
@@ -1,32 +1,3 @@
-file(GLOB QBT_TS_FILES "${qBittorrent_SOURCE_DIR}/src/lang/*.ts")
-# Custom target to update .ts files and include new strings from source files
-# Depends on Qt's LinguistTools
-get_target_property(QT_LUPDATE_EXECUTABLE Qt::lupdate IMPORTED_LOCATION)
-add_custom_target(qbt_update_translations
-                    COMMAND ${QT_LUPDATE_EXECUTABLE} -extensions ui,c,c++,cc,cpp,cxx,ch,h,h++,hh,hpp,hxx
-                                                     ${qBittorrent_SOURCE_DIR}
-                                                     -ts ${QBT_TS_FILES}
-                    WORKING_DIRECTORY "${qBittorrent_SOURCE_DIR}"
-                    VERBATIM
-                    COMMAND_EXPAND_LISTS)
-
-# Generate and configure translation files
-# -----------------------------------------------------------------------------
-# -----------------------------------------------------------------------------
-# Based on https://gist.github.com/giraldeau/546ba5512a74dfe9d8ea0862d66db412
-set_source_files_properties(${QBT_TS_FILES} PROPERTIES OUTPUT_LOCATION "${qBittorrent_BINARY_DIR}/src/lang")
-qt_add_translation(QBT_QM_FILES ${QBT_TS_FILES} OPTIONS -removeidentical -silent)
-configure_file("${qBittorrent_SOURCE_DIR}/src/lang/lang.qrc" "${qBittorrent_BINARY_DIR}/src/lang/lang.qrc" COPYONLY)
-
-if (WEBUI)
-    file(GLOB QBT_WEBUI_TS_FILES "${qBittorrent_SOURCE_DIR}/src/webui/www/translations/*.ts")
-    set_source_files_properties(${QBT_WEBUI_TS_FILES}
-        PROPERTIES OUTPUT_LOCATION "${qBittorrent_BINARY_DIR}/src/webui/www/translations")
-    qt_add_translation(QBT_WEBUI_QM_FILES ${QBT_WEBUI_TS_FILES} OPTIONS -removeidentical -silent)
-    configure_file("${qBittorrent_SOURCE_DIR}/src/webui/www/translations/webui_translations.qrc"
-        "${qBittorrent_BINARY_DIR}/src/webui/www/translations/webui_translations.qrc" COPYONLY)
-endif()
-
 # Executable target configuration
 # -----------------------------------------------------------------------------
 # -----------------------------------------------------------------------------
@@ -57,8 +28,6 @@
     # resources
     "${qBittorrent_SOURCE_DIR}/src/icons/icons.qrc"
     "${qBittorrent_SOURCE_DIR}/src/searchengine/searchengine.qrc"
-    ${QBT_QM_FILES}
-    "${qBittorrent_BINARY_DIR}/src/lang/lang.qrc" # yes, it's supposed to be "*_BINARY_DIR"
 )
 
 target_link_libraries(qbt_app PRIVATE
@@ -171,8 +140,6 @@
 
 if (WEBUI)
     target_sources(qbt_app PRIVATE
-        ${QBT_WEBUI_QM_FILES}
-        ${qBittorrent_BINARY_DIR}/src/webui/www/translations/webui_translations.qrc # yes, it's supposed to be "*_BINARY_DIR"
     )
     target_link_libraries(qbt_app PRIVATE qbt_webui)
 endif()
PATCH
echo '31664f51745bbe61afe5dff5d0a20c15699e7ee505a13d13dc290a883d57a204  qbt-mi-build.patch' | sha256sum -c -
git -C app apply --check "$w/qbt-mi-build.patch"
git -C app apply "$w/qbt-mi-build.patch"
find app -type f -exec touch -d "@$SOURCE_DATE_EPOCH" {} +
cat > base.cmake <<BASE
set(CMAKE_SYSTEM_NAME Linux)
set(CMAKE_SYSTEM_PROCESSOR mipsel)
set(CMAKE_C_COMPILER "$sdk/bin/mipsel-linux-gcc")
set(CMAKE_CXX_COMPILER "$sdk/bin/mipsel-linux-g++")
set(CMAKE_SYSROOT "$sdk/mipsel-buildroot-linux-musl/sysroot")
set(CMAKE_FIND_ROOT_PATH "$sdk/mipsel-buildroot-linux-musl/sysroot")
set(CMAKE_FIND_ROOT_PATH_MODE_PROGRAM NEVER)
set(CMAKE_FIND_ROOT_PATH_MODE_LIBRARY ONLY)
set(CMAKE_FIND_ROOT_PATH_MODE_INCLUDE ONLY)
set(CMAKE_FIND_ROOT_PATH_MODE_PACKAGE ONLY)
BASE
cat > qt-cross/mips-static-exe.cmake <<STATIC
include("$w/base.cmake")
set(CMAKE_EXE_LINKER_FLAGS_INIT "-static -no-pie")
STATIC
cat > qbt-mips-static-toolchain.cmake <<QTC
include("$w/qt-cross/mips-static-exe.cmake")
list(PREPEND CMAKE_FIND_ROOT_PATH "$qt" "$p")
list(REMOVE_DUPLICATES CMAKE_FIND_ROOT_PATH)
QTC
step Boost
tar -xjf "$root/boost_1_86_0.tar.bz2" --strip-components=1 -C "$p/include" boost_1_86_0/boost
step zlib
mkdir z
z="$root/zlib-1.3.1-src"
cp "$z"/*.c "$z"/*.h "$z"/*.in "$z/configure" z/
cd z
grep -F 'ZLIB_VERSION "1.3.1"' zlib.h
CC="${cross}gcc" AR="${cross}ar" RANLIB="${cross}ranlib" CFLAGS=-Os sh configure --static --prefix=/usr
make -j2 libz.a
cp libz.a "$p/lib/"
cp zconf.h zlib.h "$p/include/"
cd "$w"
step OpenSSL
for tool in gcc ar ranlib; do
    test "$(type -P "mipsel-linux-$tool")" = "$sdk/bin/mipsel-linux-$tool"
done
tar -xzf "$root/openssl-3.5.10.tar.gz"
cd openssl-build
perl "$w/openssl-3.5.10/Configure" linux-mips32 --cross-compile-prefix=mipsel-linux- --prefix=/usr --openssldir=/etc/ssl --libdir=lib no-shared no-module no-tests -Os
make -j2 build_sw
make DESTDIR="$stage" install_sw
step "OpenSSL metadata check"
check_paths "$p/lib/libcrypto.a"
echo "OpenSSL compiler: mipsel-linux-gcc" >&3
cd "$w"
printf 'GROUP ( "%s" "%s" )\n' "$p/lib/libcrypto.a" "$atomic" > qt-cross/libcrypto-with-atomic.a
step libtorrent
# Stabilize source_location and __FILE__ in Boost, Qt and the application.
export CXXFLAGS="-ffile-prefix-map=$w=/usr/src/mi-r3g"
export CFLAGS="$CXXFLAGS"
cmake -S lt -B lt-build -G Ninja -DCMAKE_TOOLCHAIN_FILE="$w/base.cmake" \
 -DCMAKE_BUILD_TYPE=MinSizeRel -DCMAKE_INSTALL_PREFIX=/usr -DCMAKE_INSTALL_LIBDIR=lib \
 -DBUILD_SHARED_LIBS=OFF -DBoost_NO_BOOST_CMAKE=ON -DBoost_NO_SYSTEM_PATHS=ON \
 -DBoost_INCLUDE_DIR="$p/include" -DOPENSSL_INCLUDE_DIR="$p/include" \
 -DOPENSSL_SSL_LIBRARY="$p/lib/libssl.a" -DOPENSSL_CRYPTO_LIBRARY="$p/lib/libcrypto.a" \
 -DOPENSSL_USE_STATIC_LIBS=ON -Dwebtorrent=OFF -Ddht=ON -Dencryption=ON \
 -Dbuild_examples=OFF -Dbuild_tools=OFF -Dbuild_tests=OFF
cmake --build lt-build --parallel 2
DESTDIR="$stage" cmake --install lt-build
test -s "$p/lib/libtorrent-rasterbar.a"
step Qt
tar -xJf "$root/qtbase-everywhere-src-6.6.3.tar.xz"
find qtbase-everywhere-src-6.6.3 -type f -name '*.xml' -exec touch -d "@$SOURCE_DATE_EPOCH" {} +
mkdir "$w/tools"
printf '%s\n' '#!/bin/sh' 'exec /usr/bin/gzip -n "$@"' > "$w/tools/gzip"
chmod 755 "$w/tools/gzip"
export PATH="$w/tools:$PATH"
cd qt-cross
"$w/qtbase-everywhere-src-6.6.3/configure" "-opensource" \
  "-confirm-license" \
  "-release" \
  "-optimize-size" \
  "-static" \
  "-prefix" "/usr" "-extprefix" \
  "$w/qt-mips-tls-install" \
  "-qt-host-path" \
  "$root/qt-host-6.6.3" \
  "-no-gui" \
  "-no-widgets" \
  "-no-dbus" \
  "-openssl-linked" \
  "-nomake" \
  "examples" \
  "-nomake" \
  "tests" \
  "--" \
  "-DCMAKE_TOOLCHAIN_FILE=$w/qt-cross/mips-static-exe.cmake" \
  "-DOPENSSL_INCLUDE_DIR=$w/mips-deps/usr/include" \
  "-DOPENSSL_SSL_LIBRARY=$w/mips-deps/usr/lib/libssl.a" \
  "-DOPENSSL_CRYPTO_LIBRARY=$w/qt-cross/libcrypto-with-atomic.a" \
  "-DOPENSSL_USE_STATIC_LIBS=ON" \
  "-DFEATURE_sql=ON" \
  "-DFEATURE_sql_sqlite=ON" \
  "-DFEATURE_system_sqlite=OFF"
step "Qt target build"
cmake --build . --parallel 2
step "Qt install"
grep -E '^CMAKE_(STAGING|INSTALL)_PREFIX:' CMakeCache.txt || true
grep -Eq '^CMAKE_INSTALL_PREFIX:[^=]+=/usr/?$' CMakeCache.txt
staging=$(sed -n 's/^CMAKE_STAGING_PREFIX:[^=]*=//p' CMakeCache.txt)
if [[ -n "$staging" && "${staging%/}" != "$qt" ]]; then
    echo "Unexpected staging prefix: $staging" >&3
    exit 1
fi
test ! -L "$qt"
cmake --install . --prefix "$qt"
test -s "$qt/lib/cmake/Qt6/Qt6Config.cmake"
test -s "$qt/lib/libQt6Core.a"
test -s "$qt/plugins/tls/libqopensslbackend.a"
test -s "$qt/plugins/sqldrivers/libqsqlite.a"
cd "$w"
step qBittorrent
cmake -G Ninja -S app -B build "-DBoost_INCLUDE_DIR=$w/mips-deps/usr/include" \
  "-DBoost_NO_BOOST_CMAKE=ON" \
  "-DBoost_NO_SYSTEM_PATHS=ON" \
  "-DCMAKE_BUILD_TYPE=MinSizeRel" \
  "-DCMAKE_CXX_FLAGS_MINSIZEREL=-Os -DNDEBUG" \
  "-DCMAKE_CXX_FLAGS_RELEASE=-O3 -DNDEBUG" \
  "-DCMAKE_CXX_FLAGS_RELWITHDEBINFO=-O2 -g -DNDEBUG" \
  "-DCMAKE_EXE_LINKER_FLAGS=-static -no-pie" \
  "-DCMAKE_INSTALL_LIBDIR=lib" \
  "-DCMAKE_INSTALL_PREFIX=$w/install" \
  "-DCMAKE_PREFIX_PATH=$w/qt-mips-tls-install;$w/mips-deps/usr" \
  "-DCMAKE_SKIP_RPATH=NO" \
  "-DCMAKE_TOOLCHAIN_FILE=$w/qbt-mips-static-toolchain.cmake" \
  "-DDBUS=OFF" \
  "-DGUI=OFF" \
  "-DLibtorrentRasterbar_DIR=$w/mips-deps/usr/lib/cmake/LibtorrentRasterbar" \
  "-DOPENSSL_CRYPTO_LIBRARY=$w/qt-cross/libcrypto-with-atomic.a" \
  "-DOPENSSL_INCLUDE_DIR=$w/mips-deps/usr/include" \
  "-DOPENSSL_SSL_LIBRARY=$w/mips-deps/usr/lib/libssl.a" \
  "-DOPENSSL_USE_STATIC_LIBS=ON" \
  "-DPLUGINS=OFF" \
  "-DQT_HOST_PATH=$root/qt-host-6.6.3" \
  "-DQT_HOST_PATH_CMAKE_DIR=$root/qt-host-6.6.3/lib/cmake" \
  "-DQt6BundledPcre2_DIR=$w/qt-mips-tls-install/lib/cmake/Qt6BundledPcre2" \
  "-DQt6BundledZLIB_DIR=$w/qt-mips-tls-install/lib/cmake/Qt6BundledZLIB" \
  "-DQt6CoreTools_DIR=$root/qt-host-6.6.3/lib/cmake/Qt6CoreTools" \
  "-DQt6Core_DIR=$w/qt-mips-tls-install/lib/cmake/Qt6Core" \
  "-DQt6HostInfo_DIR=$root/qt-host-6.6.3/lib/cmake/Qt6HostInfo" \
  "-DQt6Network_DIR=$w/qt-mips-tls-install/lib/cmake/Qt6Network" \
  "-DQt6Sql_DIR=$w/qt-mips-tls-install/lib/cmake/Qt6Sql" \
  "-DQt6Xml_DIR=$w/qt-mips-tls-install/lib/cmake/Qt6Xml" \
  "-DQt6ZlibPrivate_DIR=$w/qt-mips-tls-install/lib/cmake/Qt6ZlibPrivate" \
  "-DQt6_DIR=$w/qt-mips-tls-install/lib/cmake/Qt6" \
  "-DSTACKTRACE=OFF" \
  "-DSYSTEMD=OFF" \
  "-DTESTING=OFF" \
  "-DVERBOSE_CONFIGURE=OFF" \
  "-DWEBUI=ON" \
  "-DZLIB_INCLUDE_DIR=$w/mips-deps/usr/include" \
  "-DZLIB_LIBRARY=$w/mips-deps/usr/lib/libz.a"
cmake --build build --parallel 2 --target qbt_app
out=qbittorrent-nox-5.3.1-mips
"${cross}strip" --strip-all -o "$out" build/qbittorrent-nox
step verify
readelf -hld "$out" > elf.txt
grep -E 'Machine:.*MIPS' elf.txt
grep -E 'Data:.*little endian' elf.txt
grep -E 'Class:.*ELF32' elf.txt
if grep -E 'INTERP|NEEDED' elf.txt; then echo "Unexpected dynamic linkage" >&3; exit 3; fi
sha256sum "$out" mips-deps/usr/lib/*.a qt-mips-tls-install/lib/*.a qt-mips-tls-install/plugins/{tls,sqldrivers}/*.a > SHA256SUMS
head -1 SHA256SUMS >&3
check_paths "$out"
step "V4.2 comparison"
if ! echo "$expected  $out" | sha256sum -c -; then
    echo "RESULT: DIFFERENT. Candidate retained in $w" >&3
    exit 5
fi
mkdir "$run/verified"
cp "$out" "$run/verified/"
cd "$run/verified"
echo "$expected  $out" > SHA256SUMS
sha256sum -c SHA256SUMS
echo "Verified: $PWD/$out" >&3
echo "RESULT: MATCH_V42" >&3
