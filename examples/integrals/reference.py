"""Independent pulse moments by conditional integration and split quadrature."""
from pathlib import Path
import hashlib
import json
import platform

import mpmath as mp
import sympy as s


def run():
    u = s.Symbol("u", nonnegative=True)
    a, b, t = s.symbols("a b t", real=True)
    rate = s.Symbol("rate", positive=True)
    distance = abs(t-b)
    piece = s.Piecewise((b-t, t < b), (t-b, True))
    for predicate in (s.Q.negative(t-b), s.Q.positive(t-b)):
        assert s.refine(distance, predicate) == s.refine(piece, predicate)
    assert piece.subs(t, b) == distance.subs(t, b) == 0
    conditional = s.integrate(s.exp(a*u), (u, 0, s.oo), conds="separate")
    assert conditional[0] == -1/a
    # Audit the library predicate separately. For the real axis derive
    # convergence from the finite-interval primitive at both signs and zero.
    tmax = s.Symbol("T", positive=True)
    primitive = (s.exp(a*tmax)-1)/a
    assert s.simplify(s.diff(primitive,tmax)-s.exp(a*tmax)) == 0
    assert s.limit(primitive.subs(a,-rate), tmax, s.oo) == 1/rate
    assert s.limit(primitive.subs(a, rate), tmax, s.oo) == s.oo
    assert s.integrate(s.exp(0*u),(u,0,s.oo)) == s.oo
    audit = dict(predicate=str(conditional[1]),
                 negative=str(s.simplify(conditional[1].subs(a, -rate))),
                 positive=str(s.simplify(conditional[1].subs(a, rate))))
    print("raw predicate", audit)
    rows = []
    mp.mp.dps = 90
    for n in (0, 1, 2, 3, 4, 6):
        half = s.integrate(u**n * s.exp(-rate*u), (u, 0, s.oo))
        assert s.simplify(half * rate**(n+1) - s.factorial(n)) == 0
        for k, center in [("-1/8", "-7/2"), ("-1", "0"), ("-11/3", "5/4"),
                          ("0", "2"), ("3/2", "-1/2")]:
            v, c = s.Rational(k), s.Rational(center)
            params = dict(exponent=n, coefficient=k, center=center)
            # Both tails must converge independently. The integrands are
            # nonnegative, so principal-value cancellation cannot help.
            if v >= 0:
                assert s.limit(u**n*s.exp(v*u), u, s.oo) in (1, s.oo)
                rows.append(dict(**params, status="divergent"))
                continue
            value = 2*half.subs(rate, -v)
            f = distance**n * s.exp(v*distance)
            for direction in (-1, 1):
                assert s.simplify(f.subs(t, b+direction*u) - u**n*s.exp(v*u)) == 0
            c0, k0 = mp.mpf(str(c)), mp.mpf(str(v))
            def pulse(x):
                d = abs(x-c0)
                return d**n*mp.exp(k0*d)
            left = mp.quad(pulse, [-mp.inf, c0])
            right = mp.quad(pulse, [c0, mp.inf])
            expected = mp.mpf(str(value))
            assert abs(left-right) <= abs(expected)*mp.mpf("1e-72")
            assert abs(left+right-expected) <= abs(expected)*mp.mpf("1e-72")
            rows.append(dict(**params, status="finite", exact=str(value),
                             left=mp.nstr(left, 75), right=mp.nstr(right, 75)))
    return dict(schema="pulse-reference.v1", sympy=s.__version__, mpmath=mp.__version__,
                python=platform.python_version(), condition="a < 0", raw_predicate_audit=audit, half_line=str(conditional[0]),
                absolute_distance=str(piece), cases=rows)


if __name__ == "__main__":
    result = run()
    payload = (json.dumps(result, sort_keys=True, indent=2)+"\n").encode()
    Path("reference.json").write_bytes(payload)
    print(len(result["cases"]), "pulse cases", hashlib.sha256(payload).hexdigest())
