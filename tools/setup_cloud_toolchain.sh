#!/usr/bin/env bash
# Builds a devkitARM-compatible toolchain on Ubuntu without the devkitPro
# installer (used in cloud sessions where devkitPro's servers are blocked).
# On your own computer, install devkitPro normally instead (see README.md).
#
# After it finishes, build the game with:
#   source tools/cloud_env.sh && make -j8
set -euo pipefail

export DEBIAN_FRONTEND=noninteractive
sudo apt-get update -qq || true
sudo apt-get install -y -qq gcc-arm-none-eabi libnewlib-arm-none-eabi \
    libstdc++-arm-none-eabi-newlib binutils-arm-none-eabi \
    autoconf automake libtool pkg-config libfreeimage-dev \
    mgba-sdl xvfb xdotool imagemagick >/dev/null

DKP=/opt/devkitpro
SRC=/opt/gba
sudo mkdir -p "$SRC" "$DKP/tools/bin" "$DKP/devkitARM/bin"
sudo chown -R "$(id -u)" "$SRC" "$DKP"

cd "$SRC"
for repo in devkitarm-rules devkitarm-crtls gba-tools grit mmutil general-tools; do
    [ -d "$repo" ] || git clone -q --depth 1 "https://github.com/devkitPro/$repo.git"
done

# Helper programs: grit (graphics), mmutil (music), bin2s (data files)
for tool in grit mmutil general-tools; do
    (cd "$tool" && ./autogen.sh >/dev/null 2>&1 \
        && ./configure --prefix="$DKP/tools" >/dev/null && make -j8 >/dev/null && make install >/dev/null)
done

# gbafix (fixes the ROM header); the rest of gba-tools isn't needed
gcc -O2 -w -o "$DKP/tools/bin/gbafix" gba-tools/src/gbafix.c

# Make Ubuntu's ARM compiler look like devkitARM
for f in /usr/bin/arm-none-eabi-*; do ln -sf "$f" "$DKP/devkitARM/bin/"; done
cp devkitarm-rules/{base_rules,base_tools,gba_rules} "$DKP/devkitARM/"

# GBA startup code and memory layout, placed where the compiler looks
LIB=/usr/lib/arm-none-eabi/lib
(cd devkitarm-crtls && arm-none-eabi-gcc -mcpu=arm7tdmi -x assembler-with-cpp -c gba_crt0.s -o gba_crt0.o)
printf '%%include <nosys.specs>\n' > /tmp/sync-none.specs
for dir in "$LIB" "$LIB/thumb/nofp"; do
    sudo cp devkitarm-crtls/{gba_crt0.o,gba.specs,gba_cart.ld,gba_mb.specs,gba_mb.ld} /tmp/sync-none.specs "$dir/"
done

echo "Toolchain ready. Run: source tools/cloud_env.sh && make -j8"
