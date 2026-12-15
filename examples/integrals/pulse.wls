(* Native Wolfram Language replay of the real exponential pulse study. *)
ClearAll[a, b, t, u, r, n, d, check, text, trial, weight];
text[e_] := ToString[e, InputForm];
check[expr_, label_] := If[! TrueQ[expr], Print["Failed ", label]; Exit[1]];
weight[v_, power_] := If[power == 0, 1, v^power];
assume = Element[{t, b}, Reals];
split = PiecewiseExpand[Abs[t - b], assume, Reals];
check[FullSimplify[split == Abs[t - b], assume], "piecewise identity"];
check[FullSimplify[(split /. t -> b) == 0, Element[b, Reals]], "center"];
half = Integrate[Exp[a u], {u, 0, Infinity},
    Assumptions -> Element[a, Reals], GenerateConditions -> True];
check[Head[half] === ConditionalExpression, "missing condition"];
check[FullSimplify[Equivalent[half[[2]], a < 0], Element[a, Reals]], "convergence region"];
check[FullSimplify[half[[1]] == -1/a, a < 0], "half line"];
trial[n_, {k_, c_}] := Module[{pulse, radial, answer, state, value},
    pulse = weight[Abs[t - c], n] Exp[k Abs[t - c]];
    radial = weight[u, n] Exp[k u];
    check[FullSimplify[(pulse /. t -> c - u) == radial && (pulse /. t -> c + u) == radial,
        u >= 0], "substitution"];
    If[k < 0,
        answer = 2 Integrate[radial, {u, 0, Infinity}];
        check[answer == 2 Factorial[n]/(-k)^(n + 1), "moment"];
        state = "finite"; value = text[answer],
        check[Limit[radial, u -> Infinity] != 0, "divergent tail"];
        state = "divergent"; value = Null
    ];
    <|"exponent" -> n, "coefficient" -> text[k], "center" -> text[c],
        "status" -> state, "exact" -> value|>
];
inputs = {{-1/8, -7/2}, {-1, 0}, {-11/3, 5/4}, {0, 2}, {3/2, -1/2}};
rows = Flatten[Table[trial[n, d], {n, {0, 1, 2, 3, 4, 6}}, {d, inputs}], 1];
check[Length[rows] == 30, "inventory"];
file = FileNameJoin[{Directory[], "wolfram-results.json"}];
check[! FileExistsQ[file], "choose a clean output folder"];
check[Export[file, <|"version" -> $Version, "system" -> $SystemID, "piecewise" -> text[split],
    "conditional" -> text[half], "cases" -> rows|>, "RawJSON"] =!= $Failed, "export"];
Print["Wrote ", file];
