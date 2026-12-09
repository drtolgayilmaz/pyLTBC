# pyLTBC

**Global elastic lateral-torsional buckling of I-section cantilevers using the Ritz energy method.**

Version **1.0.0** · MIT license

Authors: **Tolga Yılmaz, Ayşe Sefa Tezcan, and R. Tuğrul Erdem**.

pyLTBC is a Python desktop application with a Tkinter graphical interface. It evaluates the critical load parameter and corresponding fixed-end critical moment for doubly symmetric and singly symmetric I-section cantilevers. Five transverse loading cases and one end-moment case are supported, with top-flange, shear-center, and bottom-flange load positions for transverse loads.

## Scope

- Homogeneous, isotropic, linear-elastic material, with user-defined Young's modulus `E` and Poisson's ratio `nu`; `G = E / (2 * (1 + nu))`.
- Prismatic thin-walled I-sections and fixed-free boundary conditions, with warping restrained at the fixed support.
- Five polynomial terms per Ritz field, ten generalized coefficients, and a 10 by 10 Hessian matrix.
- An ascending determinant scan followed by SciPy's implementation of Ridders' method.

The model predicts **global elastic LTB**. It does not evaluate yielding, local plate buckling, cross-sectional distortion, axial compression, or complete code-based member strength. Separate checks or an appropriate shell/solid analysis are needed where these effects matter.

## Requirements and installation

The software was checked with **Python 3.11.7**, **Tk 8.6**, and the versions in `requirements.txt` on Windows. The GUI uses Windows window maximization; other operating systems have not been verified.

1. Install Python 3.11 with Tcl/Tk support.
2. Download this repository and open a terminal in its directory.
3. Create an environment and install the recorded dependencies:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe pyLTBC.py
```

If the `py` launcher is unavailable, use `python` instead of `py -3.11`. Tkinter is part of the Python installation and is not installed by `pip`. `python -m tkinter` can be used to check Tcl/Tk availability.

The source contains the two GUI illustrations, so no additional image files are required.

## GUI usage and units

Enter dimensions in **mm** and `E` in **MPa (N/mm²)**. The input `h` is the **clear web height**, not the total depth:

```text
d = h + tf1 + tf2
```

`bf1`, `tf1` describe the top flange; `bf2`, `tf2` describe the bottom flange; `tw` is the web thickness. The GUI rejects zero, negative, or non-finite values for all dimensions and `E` before calling the solver. The isotropic material input requires `-1 < nu < 0.5`. The load-case selector is read-only and offers cases 1–6.

Choose the load case, load position, and section symmetry, then click **Calculate**. Use **Doubly Symmetric** only when both flange widths and thicknesses are equal. The inherited GUI starting widths are 120 and 90 mm, so select **Mono Symmetric** for those starting dimensions, or change both widths to 90 mm for Cantilever 1 below. The symmetry selection is supplied by the user; it is not inferred automatically.

| Load case | Loading | Reported critical parameter | Fixed-end moment magnitude |
|---|---|---|---|
| 1 | End force `P` | kN | `P L` |
| 2 | Uniform load `q` along the full length | kN/m | `q L² / 2` |
| 3 | Uniform `q` and end force `0.5 q L` | kN/m for `q` | `q L²` |
| 4 | Uniform `q` and end force `q L` | kN/m for `q` | `1.5 q L²` |
| 5 | Equal forces `P` at `L/2` and `L` | kN for each `P` | `1.5 P L` |
| 6 | End moment `M` | kNm | `M` |

The output moment is in **kNm**. Internally, concentrated loads use N, distributed loads N/mm, and moments Nmm; numerically, 1 N/mm equals 1 kN/m. Load position has no physical effect for the end-moment case.

### Geometric messages

The interface also reports `L/Dmax`, where `Dmax = max(d, bf1, bf2)`, in three regions: below 5, from 5 to below 10, and 10 or greater. The values 5 and 10 are **provisional geometric screening markers**, with supporting comparisons limited to the configurations investigated in the associated paper. They are not universal validity thresholds. A ratio of 10 or greater does not establish validity or exclude local/distortional instability.

The messages do not prevent calculation or change the predicted critical load. Steel plate-slenderness checks are not performed automatically. The screening markers have not been validated for flange widths greater than the section depth.

## Reproduce the included examples

`examples/cases.json` contains the parameters and expected formatted results for Cantilevers 1 and 2 under all six shear-center loading cases, plus the aluminium verification example. Both sections have `L = 3000`, `h = 177.4`, `tf1 = tf2 = 11.3`, and `tw = 7.5` mm. The flange widths are 90/90 mm for Cantilever 1 and 90/45 mm for Cantilever 2. Steel examples use `E = 200000 MPa` and `nu = 0.3`.

```powershell
.venv\Scripts\python.exe examples/run_examples.py cantilever_1_load_1
.venv\Scripts\python.exe examples/run_examples.py aluminium_cantilever_1
.venv\Scripts\python.exe examples/run_examples.py --all
```

The script displays the geometric message, runs the same production solver, and compares its formatted output with the recorded result. These are regression examples, not a guarantee for arbitrary geometries.

Selected results:

| Case | Critical load | Critical moment |
|---|---|---|
| Cantilever 1, shear-center tip force | 32.20 kN | 96.59 kNm |
| Cantilever 1, shear-center uniform load | 39.86 kN/m | 179.39 kNm |
| Cantilever 1, end moment | 26.62 kNm | 26.62 kNm |
| Cantilever 2, shear-center tip force | 13.24 kN | 39.72 kNm |
| Aluminium Cantilever 1, `E = 70000 MPa`, `nu = 0.33`, shear-center tip force | 11.19 kN | 33.56 kNm |

In the paper, the corresponding aluminium shell result is 11.03 kN (33.09 kNm), giving a relative load difference of approximately 1.43%. Shell models and third-party reference datasets are not included in this repository.

## Use the solver from Python

Importing the module does not open the GUI:

```python
from pyLTBC import pyLTBC

result = pyLTBC(
    e=200000, L=3000, h=177.4,
    bf1=90, bf2=90, tf1=11.3, tf2=11.3, tw=7.5,
    loadType=1, loadPosition=0, sym=0, poisson=0.3,
)
print(result)
```

`loadPosition`: `-1` = top flange, `0` = shear center, `1` = bottom flange. `sym`: `0` = doubly symmetric, `1` = singly symmetric. Supply these selections explicitly when reproducing an example. The function returns a formatted string or `None` if no critical value is found in the search range. Direct callers must validate their inputs.

## Numerical limits

The solver scans 1,000 linear values over `[1e-4, 1)`, followed by 20,000 logarithmic values over `[1, 1e20]`, in units of the active internal load parameter. It refines sign-changing intervals in ascending order and returns the first successfully refined root. This is not a universal guarantee of detecting the smallest positive root: even-multiplicity roots, multiple roots within a sampling interval, roots outside the range, or numerical conditioning can cause missed roots.

The symbolic formulation and determinant grid are rebuilt for each calculation. The interface may remain busy while the calculation is running. No solver CPU-time advantage over finite element software is claimed.

## Section constants

The Saint-Venant torsion constant uses the individual flange widths and thicknesses and the distance between flange centres:

```text
J = (bf1 * tf1³ + bf2 * tf2³ + h0 * tw³) / 3
h0 = h + (tf1 + tf2) / 2
```

The web contribution uses `h0`. The included paper verification sections have equal flange thicknesses. Unequal-thickness section calculations have regression checks but are not presented as additional shell-FEA validation.

## Checks

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The checks cover the included paper examples, aluminium input, the unequal-thickness section expression, screening boundaries, GUI input validation, and preservation of the embedded images. They do not validate the model for all possible inputs.

## Citation

`CITATION.cff` provides the software citation, authors, and version.

### Associated paper — publication details pending

The associated paper is currently in the proof stage. Its final journal reference, DOI, and publisher link will be added here after publication. The manuscript and proof files are not included in this repository.

## License

MIT. See [LICENSE](LICENSE).
