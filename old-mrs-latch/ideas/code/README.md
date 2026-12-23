How the four idea pictures were made. These files work on a copy of `rt.cpp` in a scratch folder, so the films stay as they are.

1. Copy this folder to a scratch folder and go there. Run `python3 sealtex.py`, `python3 housetex.py`, then `python3 mkrt.py`, which writes `rt2.cpp`.
2. `g++ -O3 -march=native -ffast-math -fno-finite-math-only -std=c++17 -pthread rt2.cpp -o rt_pv2 && cp rt_pv2 rt_pv`
3. `mkdir buf; IDEA=house python3 pv.py go 540 6` (also `col`, `hide`, `seal`). For full size: `go 1080 14`.

When an idea is picked, move its object (`stumpD`, `axeD`, `colD`, `sealD` or `houseD`) into `rt.cpp`, and its shadow (`drw_…`) into the new story file.
