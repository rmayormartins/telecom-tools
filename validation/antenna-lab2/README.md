# Validation of Antenna Lab 2 against NEC-2

Twenty wire antennas solved with the engine embedded in `antenna-lab2.html` and with NEC-2 (through PyNEC). `validation.csv` holds the results.

    pip install PyNEC numpy
    python validate.py

`solve.js` extracts the solver from the page and runs it in Node.js, so the code tested is the code that students use.

| Result (20 antennas, default mesh) | Median | Maximum |
|---|---|---|
| Impedance difference, relative to abs(Z) | 5.3% | 8.9% |
| Reflection coefficient difference (50 ohm) | 0.026 | 0.044 |
| Directivity difference | | 0.09 dB |

Notes:

- The NEC-2 mesh is three times finer. Columns ending in `_fine` use the same refinement in the lab.
- The lab places the voltage gap on a node and NEC-2 excites a segment. At junctions the two source models differ, and the average gain of NEC-2 departs from 1 by up to 8%. Directivity is corrected for it.
- Not modeled: real (lossy) ground, conductor losses, loads and transmission lines.

## Figures of the article

The `figures` folder reproduces Figures 2, 4, 5 and 6. `coup.json`, `build.json` and `data.json` hold the data.

    pip install PyNEC numpy matplotlib
    cd figures
    node compute.js   # Figures 2 and 5: coup.json, build.json
    python data.py    # Figure 4: data.json
    python figs.py    # draws the PDF files

The comparison code and the figure scripts were developed with the assistance of Claude (Anthropic).
