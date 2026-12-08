#!/bin/bash
# cm-FeedLab: compila Palace (awslabs, FEM in frequenza) e lo impacchetta in un archivio autonomo per Linux/WSL2:
#   palace-<ver>-linux-x86_64.tar.gz  ->  palace/bin/{palace-x86_64.bin,mpiexec}  palace/lib/*.so  palace/VERSION
# Nessun pacchetto da installare sul PC dell'utente: le librerie (MPICH, OpenBLAS, gfortran...) sono nell'archivio.
# Uso: bash tools/palace/build_palace.sh [versione=v0.20.0] [dir_lavoro=/tmp/palace-build]
set -euo pipefail
VER=${1:-v0.20.0}; W=${2:-/tmp/palace-build}; J=$(nproc)
sudo apt-get update -q
sudo apt-get install -y -q build-essential gfortran cmake git pkg-config libmpich-dev mpich \
     libopenblas-dev liblapack-dev patchelf zlib1g-dev
# Palace 0.20 usa constexpr std::string: serve GCC >= 12 (Ubuntu 22.04 ha GCC 11 di default)
if [ "$(gcc -dumpversion | cut -d. -f1)" -lt 12 ]; then
  sudo apt-get install -y -q gcc-12 g++-12 gfortran-12
  export CC=gcc-12 CXX=g++-12 FC=gfortran-12 MPICH_CC=gcc-12 MPICH_CXX=g++-12 MPICH_FC=gfortran-12 MPICH_F90=gfortran-12
fi
mkdir -p "$W" && cd "$W"
[ -d src ] || git clone -q --depth 1 --branch "$VER" https://github.com/awslabs/palace.git src
cmake -S src -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_INSTALL_PREFIX="$W/install" \
      -DMPI_C_COMPILER=mpicc.mpich -DMPI_CXX_COMPILER=mpicxx.mpich -DMPI_Fortran_COMPILER=mpif90.mpich \
      -DPALACE_WITH_OPENMP=ON -DPALACE_WITH_ARPACK=ON -DPALACE_WITH_SLEPC=OFF -DPALACE_WITH_MUMPS=OFF \
      -DPALACE_WITH_MAGMA=OFF -DPALACE_WITH_SUNDIALS=OFF -DPALACE_WITH_STRUMPACK=OFF
cmake --build build -j "$J"
P="$W/pkg/palace"; rm -rf "$W/pkg"; mkdir -p "$P/bin" "$P/lib"
cp "$W/install/bin/palace-x86_64.bin" "$P/bin/"
cp -r "$W/install/bin/schema" "$P/bin/" 2>/dev/null || true
cp "$(readlink -f "$(command -v mpiexec.hydra)")" "$P/bin/mpiexec"
# mpiexec (hydra) starts its helper from its own folder
HP=$(command -v hydra_pmi_proxy || find /usr -name hydra_pmi_proxy -type f | head -1)
cp "$(readlink -f "$HP")" "$P/bin/hydra_pmi_proxy"
# librerie condivise non di sistema (tutto tranne glibc/loader)
for exe in "$P/bin/palace-x86_64.bin" "$P/bin/mpiexec" "$P/bin/hydra_pmi_proxy"; do
  ldd "$exe" | awk '/=> \//{print $3}' | grep -vE '/(libc|libm|libdl|libpthread|librt|ld-linux)[.-]' \
    | xargs -r -I{} cp -Ln {} "$P/lib/"
done
patchelf --set-rpath '$ORIGIN/../lib' "$P/bin/palace-x86_64.bin" "$P/bin/mpiexec" "$P/bin/hydra_pmi_proxy"
for so in "$P"/lib/*.so*; do patchelf --set-rpath '$ORIGIN' "$so" || true; done
echo "$VER" > "$P/VERSION"
cp src/LICENSE "$P/LICENSE-Palace" ; cp src/THIRD-PARTY-LICENSES "$P/" 2>/dev/null || true
OUT="$W/palace-${VER#v}-linux-x86_64.tar.gz"
tar -C "$W/pkg" -czf "$OUT" palace
ls -la "$OUT"; du -sh "$P"
# prova: l'archivio deve partire da solo
"$P/bin/palace-x86_64.bin" --help >/dev/null 2>&1 || "$P/bin/palace-x86_64.bin" 2>&1 | head -5
