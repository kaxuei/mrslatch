#!/bin/sh
# Builds the two light programs. Needs g++ (on Windows: use WSL).
set -e
g++ -O3 -march=native -ffast-math -fno-finite-math-only -std=c++17 -pthread rt.cpp -o rt
g++ -O3 -march=native -ffast-math -std=c++17 -shared -fPIC -pthread comp.cpp -o libcomp.so
mkdir -p buf out
echo "Built. Next: python3 plates.py"
