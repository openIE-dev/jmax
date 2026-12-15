"""Independent real-domain examples for H03. Uses no JMax output."""
import json
from pathlib import Path

import sympy as s
from sympy.calculus.util import continuous_domain

x, y, a = s.symbols("x y a", real=True)
R = s.S.Reals


def intervals(values):
    if values == s.S.EmptySet:
        return []
    if isinstance(values, s.Union):
        return sorted(sum((intervals(v) for v in values.args), []),
                      key=lambda pair: s.Rational(pair[0]) if pair[0] != "-oo" else -s.oo)
    if isinstance(values, s.FiniteSet):
        return [[str(v), str(v), True, True] for v in sorted(values)]
    if isinstance(values, s.Interval):
        return [[str(values.start), str(values.end),
                 not values.left_open, not values.right_open]]
    raise ValueError(values)


def rational(label, num, den, relation, allowed=R):
    # Capture the original denominator before SymPy cancels common factors.
    holes = s.solveset(den, x, domain=R)
    domain = allowed - holes
    f = s.cancel(num / den)
    op = dict(eq=s.Eq, ne=s.Ne, lt=s.Lt, gt=s.Gt, le=s.Le, ge=s.Ge)[relation]
    result = op(f, 0).as_set() & domain
    return dict(case=label, numerator=str(num), denominator=str(den), relation=relation,
                assume=intervals(allowed), domain=intervals(domain), reduced=str(f),
                solution=intervals(result))


def systems(label, f, g):
    matrix, rhs = s.linear_eq_to_matrix([f, g], (x, y))
    det = matrix.det()
    zeros = s.solveset(det, a, domain=R)
    answer = tuple(next(iter(s.linsolve((matrix, rhs), x, y))))
    assert all(s.cancel(eq.subs({x: answer[0], y: answer[1]})) == 0 for eq in (f, g))
    branches = []
    for point in sorted(zeros):
        m, r = matrix.subs(a, point), rhs.subs(a, point)
        kind = "none" if m.rank() < m.row_join(r).rank() else "infinite"
        sol = s.linsolve((m, r), x, y)
        assert (kind == "none") == (sol == s.S.EmptySet)
        branches.append(dict(point=str(point), kind=kind, solution=str(sol)))
    return dict(case=label, equations=[str(f), str(g)], unique=intervals(R-zeros),
                values=list(map(str, answer)), exceptions=branches)


def run():
    cases = [
        rational("identity", 0, x, "eq"),
        rational("cancelled-root", (x-1)**2, x-1, "eq"),
        rational("simple-hole", x**2-1, x-1, "eq"),
        rational("double-hole", (x+1)*(x-2), (x-2)**2, "ge"),
        rational("strict", x-3, x+2, "gt"),
        rational("closed-zero", x-3, x+2, "ge"),
        rational("sign-change", (x-3)*(x+2), x, "lt"),
        rational("isolated", (x+1)**2, 1, "le"),
        rational("excluded-isolated", (x+1)**2, 1, "le", s.Interval(0, s.oo)),
        rational("positive", x**2-4, x-2, "gt", s.Interval.open(0, s.oo)),
        rational("multiple-exclusions", 1, (x-1)*(x+1), "ne"),
        rational("rational-cut", 2*x-1, 3*x+4, "le"),
        rational("window", x**2-1, x-1, "ge", s.Interval(-2, 2)),
    ]
    assert cases[0]["solution"] == [["-oo", "0", False, False], ["0", "oo", False, False]]
    assert cases[1]["solution"] == []
    assert cases[2]["solution"] == [["-1", "-1", True, True]]
    functions = []
    for f in (s.sqrt(x**2), s.sqrt(x-2), s.log(x+1), 1/s.sqrt(x-1)):
        for assumption, allowed in (("real", R), ("positive", s.Interval.open(0, s.oo)),
                                     ("negative", s.Interval.open(-s.oo, 0))):
            functions.append(dict(expression=str(f), assumption=assumption,
                                  domain=intervals(continuous_domain(f, x, allowed)),
                                  refined=str(s.refine(f, getattr(s.Q, assumption)(x)))))
    systems_data = [
        systems("symmetric", a*x+y-1, x+a*y-1),
        systems("inconsistent", a*x+y-1, x+a*y-2),
        systems("zero-pivot", a*x-1, y-x),
        systems("zero-matrix", a*x, a*y),
        systems("unique", x+y-a, x-y-1),
    ]
    return dict(sympy=s.__version__, rational=cases, functions=functions, systems=systems_data)


if __name__ == "__main__":
    data = run()
    Path("reference.json").write_text(json.dumps(data, sort_keys=True, indent=2)+"\n")
    print(len(data["rational"]), "rational cases,", len(data["functions"]),
          "assumption cases,", len(data["systems"]), "systems with SymPy", data["sympy"])
