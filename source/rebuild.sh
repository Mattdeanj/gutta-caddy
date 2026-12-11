#!/bin/sh
# Rebuild Gutta Caddy V13 from the original files.
# Work folder: $GC_HOME if set, otherwise your home folder ($HOME). Example: GC_HOME=/tmp/gc-build sh rebuild.sh
set -e
H=${GC_HOME:-$HOME}; export GC_HOME="$H"; SRC=$(cd "$(dirname "$0")" && pwd)
pip install trimesh "manifold3d<4" shapely rtree scipy matplotlib pillow --break-system-packages -q
mkdir -p $H/x1 $H/x2 $H/out12 $H/deliver $H/work
unzip -o -q "$SRC/../originals/Original-Slider-32-Strong-Snap-On-Sliders-A1.3mf" -d $H/x1
unzip -o -q "$SRC/../originals/Original-V3-Four-Bodies-Dual-Logo-A1.3mf" -d $H/x2
unzip -o -q "$SRC/templates/Gutta-Caddy-V12-Body-A1.3mf" -d $H/out12     # 3MF template pack13.py builds on
cp "$SRC"/*.py $H/work/ && cd $H/work
NORINSE=1 python3 build.py                      # stage 1: raised rails, shortened wells, moved labels
for f in navy_v navy_f white_v white_f; do cp $f.npy s1_$f.npy; done
python3 stage2.py                               # stage 2: everything else -> navy/white/orange meshes
python3 make_slider.py
python3 pack13.py                               # -> $H/deliver/Gutta-Caddy-V13-Body-3color-A1.3mf
echo "done: see $H/deliver"
