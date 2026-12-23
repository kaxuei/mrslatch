#!/bin/sh
# Builds the two light programs. Needs g++ (on Windows: use WSL).
# With AVX-512 it also builds the fast ones: draw (draws, about 4 to 10 times faster than rt) and a faster libcomp.so (finishes the frames). See SPEED.md
set -e
g++ -O3 -march=native -ffast-math -fno-finite-math-only -std=c++17 -pthread rt.cpp -o rt
if grep -q avx512dq /proc/cpuinfo 2>/dev/null; then
  F="-O3 -march=native -mprefer-vector-width=512 -ffast-math -fno-finite-math-only -std=c++17 -pthread"
  g++ $F draw.cpp -o draw -lmvec -lm
  g++ $F -shared -fPIC finish.cpp -o libcomp.so -lmvec -lm
else
  echo "No AVX-512 here, so the slow programs do the work. The pictures are just as good."
  g++ -O3 -march=native -ffast-math -std=c++17 -shared -fPIC -pthread comp.cpp -o libcomp.so
fi
mkdir -p buf out
echo "Built. Next: python3 plates.py"
