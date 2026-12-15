# Where does the solar energy go?

Open [solar.jmnb](solar.jmnb) in [JMax Notebook](https://charlot-lang.dev/notebook/) and select **Run fresh**. The six current–voltage curves use the Canadian Solar CS5P-220M parameters and operating conditions in [pvlib’s published example](https://pvlib-python.readthedocs.io/en/stable/gallery/iv-modeling/plot_singlediode.html). At a fixed 400 W/m², raising cell temperature from 25 to 55 °C cuts peak power from 89.20 to 75.98 W. Try changing the temperature in one cell.

## Trace the losses

The final cell simulates twelve five-minute intervals. Each interval uses one of the six reference conditions. During three intervals a moving shadow uniformly attenuates the entire module. Cell temperature follows the prescribed profile. An ideal tracker would select the new maximum-power voltage immediately. Here the controller starts on target, then runs one interval behind. A 150 W converter caps delivered power. Raise its limit to 200 W and run the cell again to isolate the cost of clipping.

| Quantity | Modeled energy in one hour |
|---|---:|
| Maximum available without shade | 132.605 Wh |
| Lost to shade | 21.763 Wh |
| Lost to delayed tracking | 1.868 Wh |
| Lost to clipping | 3.438 Wh |
| Delivered DC | 105.536 Wh |

These are scenario results for a single module. They exclude substring mismatch, bypass diodes, hot spots, inverter losses and battery behavior. The sequence and controller are synthetic. There are no field measurements.

## Reproduce the comparison

The study uses [De Soto temperature and irradiance scaling](https://pvlib-python.readthedocs.io/en/stable/reference/generated/pvlib.pvsystem.calcparams_desoto.html). JMax computes current directly at 101 internal diode voltages per curve. Terminal voltage equals internal voltage minus the drop across series resistance. Newton steps solve for both endpoints and the zero derivative of power with respect to diode voltage. The fixed step counts were checked for these inputs only.

The Python verifier uses pvlib's independent Lambert W calculation at each terminal voltage and evaluates the delayed controller from a separately specified sequence of condition indices. It checks all six published peak powers, every delivered interval and the energy balance. Altering a current sample or shifting tracking loss must fail verification. It also requires the notebook to match [generate.py](generate.py). Keep edited copies under a different name.

With Python 3.11 or newer and JMax 0.1.14 installed, run the following from this directory.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python check.py "$(command -v jmax)"
```

The five maximum absolute errors on each PASS solar line are current in A, operating-point values in their original units, published rounded peak power in W, interval power in W and energy terms in Wh. Limits are 1e-8, 1e-5, 5.1e-7, 1e-5 and 1e-5 respectively.
