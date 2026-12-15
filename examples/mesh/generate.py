"""Write a self-contained JMax study. The matrices and solves run in JMax."""
from pathlib import Path
import json
import re

levels = (4, 8, 16, 32)
problems = {
    "heat": ("Solid conduction", "Temperature in °C", "20.0", "0.0",
             "2.0 * 10.0 * pi2 * sin(p * t) / 2.0", "10.0 * sin(p * t)",
             "A rod with conductivity 2 W/(m K) has 20 °C ends and volumetric heating 20π² sin(πx) W/m³. Solve −2T″ = q for the rise above 20 °C. The reference temperature is 20 + 10 sin(πx) °C."),
    "wave": ("Driven transverse electric field", "Electric field in V/m", "0.0", "4.0",
             "(pi2 - 4.0) * sin(p * t)", "sin(p * t)",
             "Between perfect conductors, the tangential field vanishes at both ends. Use the real scalar time-harmonic wave equation −E″ − k²E = S, with k = 2 rad/m and S = (π² − 4) sin(πx) V/m³. The reference field is sin(πx) V/m. The drive is away from the first eigenfrequency."),
    "flow": ("Viscous channel flow", "Axial speed in m/s", "0.0", "0.0",
             "0.12 * t * (1.0 - t) / 0.01", "t - 2.0*t*t*t + t*t*t*t",
             "For steady, fully developed flow between no-slip plates, x measures distance across the gap. Dynamic viscosity is 0.01 Pa s and axial forcing is 0.12 x(1 − x) N/m³. Solve −0.01 u″ = f. The reference speed is x − 2x³ + x⁴ m/s.")
}

def generate(shared=False):
    cells = []
    def add(kind, text):
        cells.append(dict(type=kind,source=text))
    add("md", "# Mesh convergence on a one-metre domain\n\nEach field uses a centered second difference on 4, 8, 16 and 32 equal intervals. The endpoint values are imposed exactly. Interior rows have −1 on either side of the diagonal. Each plot shows the numerical field with its boundary values, followed by three numbers giving interval count, grid-weighted L² error and midpoint value. Compare successive errors. An error ratio near four indicates second-order convergence. Each grid runs independently. These manufactured solutions check discretization and implementation. They are not experimental measurements.")
    if shared:
        cells[0]["source"] = cells[0]["source"].split("Each grid runs independently.")[0]+"Summary cells read earlier errors to compute the order of convergence."
    for key, (title, label, base, shift, rhs, exact, description) in problems.items():
        add("md", "## " + title + "\n\n" + description)
        errors = []
        for n in levels:
            m = n-1
            # Use explicit stencil rows so every coefficient is inspectable.
            rows = ["["+",".join("diag" if i==j else "-1.0" if abs(i-j)==1 else "0.0"
                                 for j in range(m))+"]" for i in range(m)]
            coords = f"[i*h for i in 1..{n}]"
            matrix = "\n".join(f"let row{i} = {r}" for i,r in enumerate(rows))
            matrix += "\nlet a = ["+",".join(f"row{i}" for i in range(m))+"]"
            samples = ",".join(f"{base}+u[{i}]" for i in range(m))
            text = f"""let p = 3.141592653589793
let pi2 = p * p
let h = 1.0/{n}
let diag = 2.0 - {shift} * h*h
let x = {coords}
{matrix}
let b = [h*h*({rhs}) for t in x]
let u = solve(a,b)
let refval = [{exact} for t in x]
let diff = u - refval
let error = sqrt(h*sum(diff .* diff))
let axis = [i*h for i in 0..={n}]
let field = [{base},{samples},{base}]
plot line axis, field, title="{title} · {n} intervals", xlabel="x (m)", ylabel="{label}"
[{n},error,field[{n//2}]]"""
            if shared:
                # Keep the four solutions for each field in the notebook workspace.
                tag = f"{key}{n}"
                text = re.sub(r"\b(row[0-9]+|p|pi2|h|diag|x|a|b|u|refval|diff|axis|field|error)\b",
                              lambda m: m[0]+"_"+tag, text.replace('xlabel="x (m)"', 'xlabel="distance (m)"').split("plot line")[0]) + (
                    f'plot line axis_{tag}, field_{tag}, title="{title} · {n} intervals", xlabel="distance (m)", ylabel="{label}"\n'
                    f'[{n},error_{tag},field_{tag}[{n//2}]]')
                errors.append("error_"+tag)
                add("code", text)
            else:
                add("code", "fn main():\n  " + text.replace("\n","\n  "))
        if shared:
            add("md", "### Error by grid size\n\nRead the four errors from coarse to fine. The final three values are the observed orders, computed as log₂ of the error ratio.")
            rates = [f"log({a}/{b})/log(2.0)" for a,b in zip(errors,errors[1:])]
            add("code", "["+",".join(errors+rates)+"]")
    return json.dumps(dict(schema="jmax.notebook.v1",cells=cells),indent=2,ensure_ascii=False)+"\n"

if __name__=="__main__":
    Path(__file__).with_name("convergence.jmnb").write_text(generate())
    Path(__file__).with_name("shared.jmnb").write_text(generate(True))
