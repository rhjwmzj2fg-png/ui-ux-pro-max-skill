#!/bin/bash
# pack the watch and the movement as two files: pack/split.sh <folder for the .glb files>
to="$(cd "$1" && pwd)"
cd "$(dirname "$0")" && node pack.mjs ../out/raw "$to/submarine.glb" watch && node pack.mjs ../out/raw "$to/eta6497.glb" calibre
