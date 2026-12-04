# FEATURES: Inventur von complex_calc

Automatisch aus der Befehls-Registry von complex_calc erzeugt. Die Beispiele stammen aus dessen Tests und README und wurden wirklich ausgeführt, die Ergebnisse sind echte Ausgaben.

- **Befehle:** 303 (mit Aliasen 342 Namen)
- **Mit ausgeführtem Beispiel:** 298. Bei den übrigen 5 steht `offen`, das Beispiel wird beim Schreiben der Paritätstests ergänzt.
- **Offline mit math.js:** 39 Befehle, numerisch. Alles andere braucht den Server.
- **Status:** `offen` / `umgesetzt` / `getestet`. Stand 04.12.2026: 298 Befehle getestet (Paritätstests gegen complex_calc), 5 umgesetzt ohne eigenen Test. Alle rechnen über `/api/evaluate` und sind im Befehls-Wähler der App.

## Globales Verhalten (muss gleich bleiben)

| Bereich | Verhalten in complex_calc | PocketCAS |
| --- | --- | --- |
| Groß-/Kleinschreibung | Befehle und ASCII-Variablen egal (`NORMCDF` = `normCdf`), `Σ` ≠ `σ` | Engine |
| Rechenmodus | `auto`, `exact`, `approx`; Strg+Enter erzwingt Dezimal | Einstellung + Button |
| Winkel | `rad` (Standard), `deg`, `grad` | Einstellung |
| Komplex | `real` (Standard, `√(-4)` ist Fehler), `rectangular`, `polar` | Einstellung |
| Anzeige | Float 6, Float 12, Fix n; normal, wissenschaftlich, technisch; dec, hex, bin | Einstellung |
| `e` und `i` | normale Variablen; Konstanten sind `ℯ`/`@e` und `ⅈ`/`@i`; umschaltbar | Tasten + Einstellung |
| Funktionsaufruf | `a(b+c)` ist ein Aufruf, außer `a` hat einen Wert | Engine |
| Operatoren | EOS-Reihenfolge, `\|` (with), `►`, `:=`, `→`, `⇒`, `⇔`, `.+ .* ./ .^`, `%`, `!`, `ᵀ` | Engine + Tastenfeld |
| Eingabekürzel | `@e @i @> @t => <= <=> =: infinity sqrt( derivative( integral( sumSeq(` | Normalisierer |
| Zahlenformate | `0b101`, `0hF`, `2.5E2`, Winkel in Grad/Minuten/Sekunden | Engine |
| Ergebnisvariablen | Statistik schreibt `stat.*`, `Ans` | Sitzung pro Heft |
| Sitzung | Variablen und Funktionen (`Define`) gelten über alle Seiten | serverseitig pro Sitzung, begrenzt |
| Bibliotheken | `MyLib/*.txt`, `LibPub`/`LibPriv`, `libShortcut` | im Heft statt im Dateisystem |

## Oberflächen-Funktionen (neu gestaltet, Funktion bleibt)

| complex_calc | Datei | PocketCAS | Status |
| --- | --- | --- | --- |
| Rechner mit Verlauf und 2D-Mathe | `gui/calculator_page.py` | Rechner-Seite, KaTeX (`CalculatorPage.vue`, `MathOutput.vue`) | umgesetzt |
| Katalog | `gui/catalog.py` | Befehls-Wähler mit Suche (`CommandPicker.vue`) | umgesetzt |
| Vorlagen | `gui/calculator_page.py` | Vorlagen-Tasten | offen |
| Nummerierte Menüs und Assistenten | `menus.py`, `gui/wizard_dialog.py` | Menü-Blatt, Formular-Dialoge | offen |
| Graphen: Funktion, parametrisch, polar, Streuung, Zoom, Trace, Wertetabelle, log. Achsen | `gui/graphs_page.py` | Graph-Seite mit Pinch-Zoom | offen |
| Graph-Analyse: Nullstelle, Min, Max, Schnittpunkt, Wendepunkt, dy/dx, Integral | `analysis/graph_analysis.py` | Server-Endpoint + Markierungen | offen |
| Listen und Tabelle mit Spaltenformeln, Statistik, Quick Graph | `spreadsheet.py`, `gui/lists_page.py` | Tabellen-Seite | offen |
| Programm-Editor | `gui/program_editor.py` | Editor-Seite | offen |
| Mehrere Seiten mit gemeinsamen Variablen | `gui/main_window.py` | Tabs im Heft | offen |
| Deutsch und Englisch | `i18n.py` | Oberfläche Deutsch, laut Auftrag | offen |
| Terminal-REPL | `cli/repl.py` | entfällt, kein Rechenumfang | – |

## In complex_calc selbst nicht vorhanden

Laut `UNSURE_SYNTAX.md`: `RefreshProbeVars`, Hub-Befehle (`Send`, `Get`, `GetStr`), Einheitensystem-Einstellung, Vektor-Anzeigeformat, `.tns`-Dateien, Gleichungs-, Folgen-, DGL- und Ungleichungsplots. Sie gehören nicht zur Parität. **Steckbriefaufgaben** sind neu und kommen aus dem Auftrag.

## Befehle

### Elementar und Zahlen (56)

| Befehl | Syntax | Beispiel → Ergebnis | Sonderfälle | complex_calc | PocketCAS | Status | Test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `abs` | `abs(Expr)` | `abs(-3)` → `3` | wirkt auf Listen | `functions/elementary.py:abs_` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `angle` | `angle(Expr)` | `angle(1+@i)` → `π/4` | wirkt auf Listen | `functions/elementary.py:angle_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `approxRational` | `approxRational(Expr[,Tol])` | `approxRational(0.333333333)` → `333333333/1000000000` | immer exakt; wirkt auf Listen | `functions/elementary.py:approx_rational` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `ceiling` | `ceiling(Expr)` | `ceiling(2.1)` → `3.` | wirkt auf Listen | `functions/elementary.py:ceiling_` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `comDenom` | `comDenom(Expr[,Var])` | `comDenom(1/x+1/y)` → `(1/(x·y))·(x+y)` | Variablen-Argument; wirkt auf Listen | `functions/elementary.py:com_denom` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `conj` | `conj(Expr)` | `conj(3+4@i)` → `3-4·ⅈ` | wirkt auf Listen | `functions/elementary.py:conj_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `cos` | `cos(Expr)` | `cos(x)` → `cos(x)` | wirkt auf Listen; matrixfähig | `functions/elementary.py:func` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `cosh` | `cosh(Expr)` | `cosh(0)` → `1` | wirkt auf Listen; matrixfähig | `functions/elementary.py:func` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `cosh⁻¹` | `cosh⁻¹(Expr)` | `cosh⁻¹(1)` → `0` | wirkt auf Listen; matrixfähig; Alias: arccosh | `functions/elementary.py:func` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `cos⁻¹` | `cos⁻¹(Expr)` | `cos⁻¹(1)` → `0` | wirkt auf Listen; matrixfähig; Alias: arccos, acos | `functions/elementary.py:func` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `cot` | `cot(Expr)` | `cot(π/4)` → `1` | wirkt auf Listen | `functions/elementary.py:wrapper` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `coth` | `coth(Expr)` | `coth(1.)` → `1.31304` | wirkt auf Listen | `functions/elementary.py:wrapper` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `coth⁻¹` | `coth⁻¹(Expr)` | `coth⁻¹(2.)` → `0.549306` | wirkt auf Listen; Alias: arccoth | `functions/elementary.py:wrapper` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `cot⁻¹` | `cot⁻¹(Expr)` | `cot⁻¹(1)` → `π/4` | wirkt auf Listen; Alias: arccot | `functions/elementary.py:wrapper` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `csc` | `csc(Expr)` | `csc(π/2)` → `1` | wirkt auf Listen | `functions/elementary.py:wrapper` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `csch` | `csch(Expr)` | `csch(1.)` → `0.850918` | wirkt auf Listen | `functions/elementary.py:wrapper` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `csch⁻¹` | `csch⁻¹(Expr)` | `csch⁻¹(1.)` → `0.881374` | wirkt auf Listen; Alias: arccsch | `functions/elementary.py:wrapper` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `csc⁻¹` | `csc⁻¹(Expr)` | `csc⁻¹(1)` → `π/2` | wirkt auf Listen; Alias: arccsc | `functions/elementary.py:wrapper` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `exp` | `exp(Expr)` | `exp([0,1;0,0])` → `[[1,1][0,1]]` | wirkt auf Listen; matrixfähig | `functions/elementary.py:func` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `floor` | `floor(Expr)` | `floor(2.9)` → `2.` | wirkt auf Listen | `functions/elementary.py:floor_` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `fPart` | `fPart(Number)` | `fPart(2.75)` → `0.75` | wirkt auf Listen | `functions/elementary.py:fpart_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `gcd` | `gcd(Number1,Number2)` | `gcd(12,18)` → `6` | wirkt auf Listen | `functions/elementary.py:gcd_` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `getDenom` | `getDenom(Expr)` | `getDenom(1/x+1/y)` → `x·y` | wirkt auf Listen | `functions/elementary.py:get_denom` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `getNum` | `getNum(Expr)` | `getNum((x+1)/(x-1)+1)` → `2·x` | wirkt auf Listen | `functions/elementary.py:get_num` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `imag` | `imag(Expr)` | `imag(3+4@i)` → `4` | wirkt auf Listen | `functions/elementary.py:imag_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `int` | `int(Expr)` | `int(-2.5)` → `-3.` | wirkt auf Listen | `functions/elementary.py:int_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `intDiv` | `intDiv(Number1,Number2)` | `intDiv(-7,2)` → `-3` | wirkt auf Listen | `functions/elementary.py:int_div` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `iPart` | `iPart(Number)` | `iPart(2.75)` → `2.` | wirkt auf Listen | `functions/elementary.py:ipart_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `isPrime` | `isPrime(Number)` | `isPrime(17)` → `true` | wirkt auf Listen | `functions/elementary.py:is_prime` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `lcm` | `lcm(Number1,Number2)` | `lcm(4,6)` → `12` | wirkt auf Listen | `functions/elementary.py:lcm_` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `ln` | `ln(Expr)` | `ln(ℯ)` → `1` | wirkt auf Listen; matrixfähig | `functions/elementary.py:func` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `log` | `log(Expr[,Base])` | `log(8,2)` → `3` | wirkt auf Listen; matrixfähig | `functions/elementary.py:func` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `mod` | `mod(Number1,Number2)` | `mod(17,5)` → `2` | wirkt auf Listen | `functions/elementary.py:mod_` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `nCr` | `nCr(n,r)` | `nCr(5,2)` → `10` | wirkt auf Listen | `functions/elementary.py:ncr_` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `nPr` | `nPr(n,r)` | `nPr(5,2)` → `20` | wirkt auf Listen | `functions/elementary.py:npr_` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `propFrac` | `propFrac(Expr[,Var])` | `propFrac(7/3)` → `1/3+2` | Variablen-Argument; wirkt auf Listen | `functions/elementary.py:prop_frac` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `real` | `real(Expr)` | `real(3+4@i)` → `3` | wirkt auf Listen | `functions/elementary.py:real_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `remain` | `remain(Number1,Number2)` | `remain(17,5)` → `2` | wirkt auf Listen | `functions/elementary.py:remain_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `root` | `root(Expr[,n])` | `root(8,3)` → `2` | wirkt auf Listen | `functions/elementary.py:root_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `round` | `round(Expr[,digits])` | `round(3.14159,2)` → `3.14` | immer dezimal; wirkt auf Listen | `functions/elementary.py:round_` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `sec` | `sec(Expr)` | `sec(0)` → `1` | wirkt auf Listen | `functions/elementary.py:wrapper` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `sech` | `sech(Expr)` | `sech(0)` → `1` | wirkt auf Listen | `functions/elementary.py:wrapper` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `sech⁻¹` | `sech⁻¹(Expr)` | `sech⁻¹(1)` → `0` | wirkt auf Listen; Alias: arcsech | `functions/elementary.py:wrapper` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `sec⁻¹` | `sec⁻¹(Expr)` | `sec⁻¹(1)` → `0` | wirkt auf Listen; Alias: arcsec | `functions/elementary.py:wrapper` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `sign` | `sign(Expr)` | `sign(-3)` → `-1` | wirkt auf Listen | `functions/elementary.py:sign_` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `sin` | `sin(Expr)` | `sin(30)` → `sin(30)` | wirkt auf Listen; matrixfähig | `functions/elementary.py:func` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `sinh` | `sinh(Expr)` | `sinh(0)` → `0` | wirkt auf Listen; matrixfähig | `functions/elementary.py:func` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `sinh⁻¹` | `sinh⁻¹(Expr)` | `sinh⁻¹(0)` → `0` | wirkt auf Listen; matrixfähig; Alias: arcsinh | `functions/elementary.py:func` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `sin⁻¹` | `sin⁻¹(Expr)` | `arcsin(1)` → `π/2` | wirkt auf Listen; matrixfähig; Alias: arcsin, asin | `functions/elementary.py:func` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `tan` | `tan(Expr)` | `tan(π/4)` → `1` | wirkt auf Listen; matrixfähig | `functions/elementary.py:func` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `tanh` | `tanh(Expr)` | `tanh(0)` → `0` | wirkt auf Listen; matrixfähig | `functions/elementary.py:func` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `tanh⁻¹` | `tanh⁻¹(Expr)` | `tanh⁻¹(0)` → `0` | wirkt auf Listen; matrixfähig; Alias: arctanh | `functions/elementary.py:func` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `tan⁻¹` | `tan⁻¹(Expr)` | `tan⁻¹(1)` → `π/4` | wirkt auf Listen; matrixfähig; Alias: arctan, atan | `functions/elementary.py:func` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `tCollect` | `tCollect(Expr)` | `tCollect(sin(x)*cos(x))` → `sin(2·x)/2` | wirkt auf Listen | `functions/elementary.py:t_collect` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `tExpand` | `tExpand(Expr)` | `tExpand(sin(2x))` → `2·sin(x)·cos(x)` | wirkt auf Listen | `functions/elementary.py:t_expand` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `√` | `√(Expr)` | `√(8)` → `2·√(2)` | wirkt auf Listen; matrixfähig; Alias: sqrt | `functions/elementary.py:func` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |

### Algebra (31)

| Befehl | Syntax | Beispiel → Ergebnis | Sonderfälle | complex_calc | PocketCAS | Status | Test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `arcLen` | `arcLen(Expr,Var,Start,End)` | `arcLen(x^2,x,0,1)` → `sinh⁻¹(2)/4+√(5)/2` | Variablen-Argument; wirkt auf Listen | `functions/algebra.py:arc_len` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `completeSquare` | `completeSquare(ExprOrEqn,Var)` | `completeSquare(x^2+6x+5,x)` → `(x+3)^2-4` | Variablen-Argument | `functions/algebra.py:complete_square` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `cPolyRoots` | `cPolyRoots(Poly,Var)  \|  cPolyRoots(ListOfCoeffs)` | `cPolyRoots({1,0,1})` → `{-ⅈ,ⅈ}` | komplex auch im Real-Modus; Variablen-Argument | `functions/algebra.py:c_poly_roots` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `deSolve` | `deSolve(1stOr2ndOrderODE,Var,depVar)  \|  deSolve(ODE and …` | `deSolve(y'=y,x,y)` → `y=c1·ℯ^x` | Variablen-Argument | `functions/algebra.py:de_solve` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `domain` | `domain(Expr,Var)` | `domain(1/x,x)` → `x<0 or x>0` | Variablen-Argument | `functions/algebra.py:domain_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `dominantTerm` | `dominantTerm(Expr,Var[,Point])` | `dominantTerm(x^3+x,x,∞)` → `x` | Variablen-Argument | `functions/algebra.py:dominant_term` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `euler` | `euler(Expr,Var,depVar,{Var0,VarMax},depVar0,VarStep[,eule…` | `euler(y,x,y,{0,1},1,0.5)` → `[[0,0.5,1.][1.,1.5,2.25]]` | immer dezimal; Variablen-Argument | `functions/algebra.py:euler_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `fMax` | `fMax(Expr,Var[,lowBound[,upBound]])` | `fMax(-x^2+4x,x)` → `x=2` | Variablen-Argument | `functions/algebra.py:f_max` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `fMin` | `fMin(Expr,Var[,lowBound[,upBound]])` | `fMin(x^2-4x,x)` → `x=2` | Variablen-Argument | `functions/algebra.py:f_min` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `ifFn` | `ifFn(BooleanExpr,Value_If_true[,Value_If_false[,Value_If_…` | `ifFn(2>1,10,20)` → `10` | – | `functions/algebra.py:if_fn` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `impDif` | `impDif(Equation,Var,dependVar[,Ord])` | `impDif(x^2+y^2=1,x,y)` → `-x/y` | Variablen-Argument | `functions/algebra.py:imp_dif` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `linSolve` | `linSolve(LinearEqn1 and LinearEqn2 …,{Var1,Var2,…})` | `linSolve(x+y=3 and x-y=1,{x,y})` → `{2,1}` | Variablen-Argument | `functions/algebra.py:lin_solve` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `nfMax` | `nfMax(Expr,Var[,lowBound[,upBound]])` | `nfMax(sin(x),x,0,3)` → `1.5708` | immer dezimal; Variablen-Argument | `functions/algebra.py:nf_max` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `nfMin` | `nfMin(Expr,Var[,lowBound[,upBound]])` | `nfMin(x^2-4x,x)` → `2.` | immer dezimal; Variablen-Argument | `functions/algebra.py:nf_min` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `normalLine` | `normalLine(Expr,Var,Point)  \|  normalLine(Expr,Var=Point)` | `normalLine(x^2,x,1)` → `3/2-x/2` | Variablen-Argument | `functions/algebra.py:normal_line` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `piecewise` | `piecewise(Expr1[,Cond1[,Expr2[,Cond2[,…]]]])` | `piecewise(x^2,x<0,x,x≥0)\|x=2` → `2` | – | `functions/algebra.py:piecewise_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `polyCoeffs` | `polyCoeffs(Poly[,Var])` | `polyCoeffs(3x^2+2x+1,x)` → `{3,2,1}` | Variablen-Argument | `functions/algebra.py:poly_coeffs` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `polyDegree` | `polyDegree(Poly[,Var])` | `polyDegree(x^3+x,x)` → `3` | Variablen-Argument | `functions/algebra.py:poly_degree` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `polyEval` | `polyEval(List,Expr)  \|  polyEval(List1,List2)` | `polyEval({1,2,3},2)` → `11` | – | `functions/algebra.py:poly_eval` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `polyGcd` | `polyGcd(Expr1,Expr2)` | `polyGcd(x^2-1,x^2+2x+1)` → `x+1` | – | `functions/algebra.py:poly_gcd` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `polyQuotient` | `polyQuotient(Poly1,Poly2[,Var])` | `polyQuotient(x^2-1,x-1,x)` → `x+1` | Variablen-Argument | `functions/algebra.py:poly_quotient` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `polyRemainder` | `polyRemainder(Poly1,Poly2[,Var])` | `polyRemainder(x^2+1,x-1,x)` → `2` | Variablen-Argument | `functions/algebra.py:poly_remainder` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `polyRoots` | `polyRoots(Poly,Var)  \|  polyRoots(ListOfCoeffs)` | `polyRoots({1,-5,6})` → `{2,3}` | Variablen-Argument | `functions/algebra.py:poly_roots` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `rk23` | `rk23(Expr,Var,depVar,{Var0,VarMax},depVar0,VarStep[,difto…` | `rk23(y,t,y,{0,1},1,0.5)` → `[[0,0.5,1.][1.,1.64872,2.71828]]` | immer dezimal; Variablen-Argument | `functions/algebra.py:rk23_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `series` | `series(Expr,Var,Order[,Point])` | `series(sin(x),x,3)` → `-x^3/6+x` | Variablen-Argument | `functions/algebra.py:series_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `system` | `system(Eqn1,Eqn2[,…])` | `system(x+y=2,x-y=0)` → `x+y=2 and x-y=0` | – | `functions/algebra.py:system_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `tangentLine` | `tangentLine(Expr,Var,Point)  \|  tangentLine(Expr,Var=Poin…` | `tangentLine(x^2,x,1)` → `2·x-1` | Variablen-Argument | `functions/algebra.py:tangent_line` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `taylor` | `taylor(Expr,Var,Order[,Point])` | `taylor(ℯ^(x),x,3)` → `x^3/6+x^2/2+x+1` | Variablen-Argument | `functions/algebra.py:taylor_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `when` | `when(Condition,trueResult[,falseResult][,unknownResult])` | `when(2>1,10,20)` → `10` | – | `functions/algebra.py:when_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `Π` | `Π(Expr,Var,Low,High)` | `π/4` → `π/4` | Variablen-Argument; Alias: prodSeq | `functions/algebra.py:prod_seq` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `Σ` | `Σ(Expr,Var,Low,High)` | `Σ(k,k,1,n)` → `n^2/2+n/2` | Variablen-Argument; Alias: sumSeq | `functions/algebra.py:sum_seq` | Server (SymPy/SciPy) | getestet | `test_parity.py` |

### CAS und Analysis (27)

| Befehl | Syntax | Beispiel → Ergebnis | Sonderfälle | complex_calc | PocketCAS | Status | Test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `ANOVA2way` | `ANOVA2way List1,List2[,List3,…,List10][,levRow]` | `ANOVA2way {1,2,3,4},{2,3,4,6},{5,6,7,8}` → `"Title"      "ANOVA 2-Way (Block Design…` | ohne Klammern; immer dezimal | `functions/extras.py:anova_2way` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `approx` | `approx(Expr)` | `approx(3)` → `3.` | immer dezimal | `functions/cas.py:approx_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `avgRC` | `avgRC(Expr1,Var[=Value][,Step])` | `avgRC(x^2,x=1)` → `2001/1000` | Variablen-Argument | `functions/cas.py:avg_rc` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `centralDiff` | `centralDiff(Expr1,Var[=Value][,Step])  \|  centralDiff(Exp…` | `centralDiff(x^3,x=2)` → `12.` | immer dezimal; Variablen-Argument | `functions/cas.py:central_diff` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `cFactor` | `cFactor(Expr[,Var])` | `cFactor(x^2+1,x)` → `(x-ⅈ)·(x+ⅈ)` | komplex auch im Real-Modus; Variablen-Argument | `functions/cas.py:cfactor_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `cSolve` | `cSolve(Equation,Var[=Guess])  \|  cSolve(Eqn1 and Eqn2,{Va…` | `cSolve(x^2+4x+13=0,x)` → `x=-2-3·ⅈ or x=-2+3·ⅈ` | komplex auch im Real-Modus; Variablen-Argument | `functions/cas.py:csolve_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `cZeros` | `cZeros(Expr,Var)` | `cZeros(x^2+1,x)` → `{-ⅈ,ⅈ}` | komplex auch im Real-Modus; Variablen-Argument | `functions/cas.py:czeros_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `d` | `d(Expr,Var[,Order])` | `d(x^3,x)` → `3·x^2` | Variablen-Argument; Alias: derivative | `functions/cas.py:derivative_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `exact` | `exact(Expr[,Tol])` | `exact(0.25)` → `1/4` | immer exakt | `functions/cas.py:exact_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `expand` | `expand(Expr[,Var])` | `expand((x+1)^3)` → `x^3+3·x^2+3·x+1` | Variablen-Argument | `functions/cas.py:expand_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `factor` | `factor(Expr[,Var])` | `factor(360)` → `2^3·3^2·5` | Variablen-Argument | `functions/cas.py:factor_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `freqTable►list` | `freqTable►list(List1,freqIntegerList)` | `freqTable►list({1,2},{2,3})` → `{1,1,2,2,2}` | Alias: freqTable@>list | `functions/extras.py:freq_table_to_list` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `interpolate` | `interpolate(xValue,xList,yList,yPrimeList)` | `interpolate(1.5,{1,2},{1,4},{2,4})` → `2.25` | wirkt auf Listen | `functions/extras.py:interpolate_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `limit` | `limit(Expr,Var,Point[,Direction])` | `limit(sin(x)/x,x,0)` → `1` | Variablen-Argument; Alias: lim | `functions/cas.py:limit_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `MultRegIntervals` | `MultRegIntervals Y,X1[,X2[,…[,X10]]],XValList[,CLevel]` | `MultRegIntervals {3,5,7,9,12},{1,2,3,4,5},{…` → `"Title"           "Multiple Reg Interva…` | ohne Klammern; immer dezimal | `functions/extras.py:mult_reg_intervals` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `MultRegTests` | `MultRegTests Y,X1[,X2[,X3,…[,X10]]]` | `MultRegTests {3,5,7,9,12},{1,2,3,4,5},{0,1,…` → `"Title"     "Multiple Reg Tests" ; "Reg…` | ohne Klammern; immer dezimal | `functions/extras.py:mult_reg_tests` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `nDerivative` | `nDerivative(Expr1,Var=Value[,Order])  \|  nDerivative(Expr…` | `nDerivative(x^3,x=2)` → `12.` | immer dezimal; Variablen-Argument; Alias: nDeriv | `functions/cas.py:nderivative_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `nInt` | `nInt(Expr,Var,Lower,Upper)` | `nInt(ℯ^(-x^2),x,-∞,∞)` → `1.77245` | immer dezimal; Variablen-Argument | `functions/cas.py:nint_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `nSolve` | `nSolve(Equation,Var[=Guess][,lowBound,upBound])` | `nSolve(cos(x)=x,x)` → `0.739085` | immer dezimal; Variablen-Argument | `functions/cas.py:nsolve_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `P►Rx` | `P►Rx(rExpr,θExpr)` | `P►Rx(2,π/3)` → `1` | wirkt auf Listen; Alias: P@>Rx | `functions/extras.py:p_to_rx` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `P►Ry` | `P►Ry(rExpr,θExpr)` | `P►Ry(2,π/2)` → `2` | wirkt auf Listen; Alias: P@>Ry | `functions/extras.py:p_to_ry` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `R►Pr` | `R►Pr(xExpr,yExpr)` | `R►Pr(3,4)` → `5` | wirkt auf Listen; Alias: R@>Pr | `functions/extras.py:r_to_pr` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `R►Pθ` | `R►Pθ(xExpr,yExpr)` | `R►Pθ(1,1)` → `π/4` | wirkt auf Listen; Alias: R@>Ptheta, R►Ptheta | `functions/extras.py:r_to_ptheta` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `solve` | `solve(Equation,Var[=Guess])  \|  solve(Eqn1 and Eqn2,{Var1…` | `solve(x^2>4,x)` → `x<-2 or x>2` | Variablen-Argument | `functions/cas.py:solve_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `warnCodes` | `warnCodes(Expr1,StatusVar)` | `warnCodes(1+1,w)` → `2` | Variablen-Argument | `functions/extras.py:warn_codes` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `zeros` | `zeros(Expr,Var)` | `zeros(x^3-x,x)` → `{-1,0,1}` | Variablen-Argument | `functions/cas.py:zeros_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `∫` | `∫(Expr,Var[,Lower,Upper])` | `∫(x^2,x,0,3)` → `9` | Variablen-Argument; Alias: integral | `functions/cas.py:integral_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |

### Listen (31)

| Befehl | Syntax | Beispiel → Ergebnis | Sonderfälle | complex_calc | PocketCAS | Status | Test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `augment` | `augment(List1,List2)  \|  augment(Matrix1,Matrix2)` | `augment({1,2},{3})` → `{1,2,3}` | matrixfähig | `functions/lists.py:augment` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `char` | `char(Integer)` | `char(65)` → `"A"` | wirkt auf Listen | `functions/lists.py:char_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `count` | `count(Value1orList1[,Value2orList2[,...]])` | `count(2,{1,3},5)` → `4` | – | `functions/lists.py:count_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `countIf` | `countIf(List,Criteria)` | `countIf({1,3,3,7},3)` → `2` | Argument unausgewertet | `functions/lists.py:count_if` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `cumulativeSum` | `cumulativeSum(List)` | `cumulativeSum({1,2,3})` → `{1,3,6}` | matrixfähig | `functions/lists.py:cumulative_sum` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `delVoid` | `delVoid(List)` | `delVoid({1,_,3})` → `{1,_,3}` | – | `functions/lists.py:del_void` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `dim` | `dim(List)  \|  dim(Matrix)  \|  dim(String)` | `dim("hello")` → `5` | matrixfähig | `functions/lists.py:dim_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `expr` | `expr(String)` | `expr("2+3")` → `5` | – | `functions/lists.py:expr_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `exp►list` | `exp►list(Expr,Var)` | `exp►list(x=1 or x=2,x)` → `{1,2}` | Variablen-Argument; Alias: exp@>list | `functions/lists.py:exp_to_list` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `Fill` | `Fill Expr,listVar  \|  Fill Expr,matrixVar` | `l:={1,2,3} : Fill 7,l : l` → `{7,7,7}` | ohne Klammern; Variablen-Argument | `functions/lists.py:fill_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `format` | `format(Expr[,formatString])  formatString: "F[n]" "S[n]" …` | `format(1234.5,"S2")` → `"1.23E3"` | – | `functions/lists.py:format_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `frequency` | `frequency(List1,binsList)` | `frequency({1,2,3,4,5,6},{2,4})` → `{2,2,2}` | – | `functions/lists.py:frequency_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `inString` | `inString(srcString,subString[,Start])` | `inString("hello","ll")` → `3` | – | `functions/lists.py:in_string` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `isVoid` | `isVoid(Expr)` | `isVoid({1,_,3})` → `{false,false,false}` | wirkt auf Listen | `functions/lists.py:is_void` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `left` | `left(sourceString[,Num])  \|  left(List[,Num])  \|  left(Co…` | `left("hello",2)` → `"he"` | – | `functions/lists.py:left_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `list►mat` | `list►mat(List[,elementsPerRow])` | `list►mat({1,2,3,4},2)` → `[[1,2][3,4]]` | Alias: list@>mat | `functions/lists.py:list_to_mat` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `mat►list` | `mat►list(Matrix)` | `mat►list([1,2;3,4])` → `{1,2,3,4}` | matrixfähig; Alias: mat@>list | `functions/lists.py:mat_to_list` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `mid` | `mid(sourceString,Start[,Count])  \|  mid(List,Start[,Count…` | `mid("hello",2,3)` → `"ell"` | – | `functions/lists.py:mid_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `newList` | `newList(numElements)` | `newList(3)` → `{0,0,0}` | – | `functions/lists.py:new_list` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `ord` | `ord(String)` | `ord("A")` → `65` | wirkt auf Listen | `functions/lists.py:ord_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `right` | `right(sourceString[,Num])  \|  right(List[,Num])  \|  right…` | `right(x=3)` → `3` | – | `functions/lists.py:right_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `rotate` | `rotate(Integer[,#ofRotations])  \|  rotate(List[,#ofRotati…` | `rotate({1,2,3},1)` → `{2,3,1}` | – | `functions/lists.py:rotate_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `seq` | `seq(Expr,Var,Low,High[,Step])` | `seq(n^2,n,1,5)` → `{1,4,9,16,25}` | Variablen-Argument | `functions/lists.py:seq_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `seqGen` | `seqGen(Expr,Var,depVar,{Var0,VarMax}[,ListOfInitTerms[,Va…` | `seqGen(u(n-1)*2,n,u,{1,5},{1})` → `{1,2,4,8,16}` | Variablen-Argument | `functions/lists.py:seq_gen` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `seqn` | `seqn(Expr(u,n)[,ListOfInitTerms[,nMax[,CeilingValue]]])` | `seqn(2u(n-1),{1},5)` → `{1,2,4,8,16}` | – | `functions/lists.py:seqn_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `shift` | `shift(Integer[,#ofShifts])  \|  shift(List[,#ofShifts])  \|…` | `shift("abc",1)` → `"bc "` | – | `functions/lists.py:shift_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `SortA` | `SortA List1[,List2][,List3]...` | `l:={3,1,2} : SortA l : l` → `{1,2,3}` | ohne Klammern; Variablen-Argument | `functions/lists.py:sort_a` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `SortD` | `SortD List1[,List2][,List3]...` | `l:={3,1,2} : SortD l : l` → `{3,2,1}` | ohne Klammern; Variablen-Argument | `functions/lists.py:sort_d` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `string` | `string(Expr)` | `string(1/3)` → `"1/3"` | – | `functions/lists.py:string_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `sumIf` | `sumIf(List,Criteria[,SumList])` | `sumIf({1,2,3,4},?>2)` → `7` | Argument unausgewertet | `functions/lists.py:sum_if` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `ΔList` | `ΔList(List)` | `ΔList({1,4,9,16})` → `{3,5,7}` | Alias: deltaList | `functions/lists.py:delta_list` | Server (SymPy/SciPy) | getestet | `test_parity.py` |

### Matrizen und Vektoren (29)

| Befehl | Syntax | Beispiel → Ergebnis | Sonderfälle | complex_calc | PocketCAS | Status | Test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `charPoly` | `charPoly(squareMatrix,Var)` | `charPoly([1,2;3,4],x)` → `x^2-5·x-2` | Variablen-Argument; matrixfähig | `functions/matrices.py:char_poly` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `colAugment` | `colAugment(Matrix1,Matrix2)` | `colAugment([1,2],[3,4])` → `[[1,2][3,4]]` | matrixfähig | `functions/matrices.py:col_augment` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `colDim` | `colDim(Matrix)` | `colDim([1,2,3;4,5,6])` → `3` | matrixfähig | `functions/matrices.py:col_dim` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `colNorm` | `colNorm(Matrix)` | `colNorm([1,-2;3,4])` → `6` | matrixfähig | `functions/matrices.py:col_norm` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `constructMat` | `constructMat(Expr,Var1,Var2,numRows,numCols)` | `constructMat(i+j,i,j,2,2)` → `[[2,3][3,4]]` | Variablen-Argument | `functions/matrices.py:construct_mat` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `corrMat` | `corrMat(List1,List2[,…[,List20]])` | `corrMat(a,b)` → `[[1.,0.999105][0.999105,1.]]` | immer dezimal | `functions/matrices.py:corr_mat` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `crossP` | `crossP(List1,List2)  \|  crossP(Vector1,Vector2)` | `crossP([1,0,0],[0,1,0])` → `[0,0,1]` | matrixfähig | `functions/matrices.py:cross_p` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `det` | `det(squareMatrix[,Tolerance])` | `det([1,2;3,4])` → `-2` | matrixfähig | `functions/matrices.py:det_` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `diag` | `diag(List)  \|  diag(rowMatrix)  \|  diag(columnMatrix)  \| …` | `diag({1,2})` → `[[1,0][0,2]]` | matrixfähig | `functions/matrices.py:diag_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `dotP` | `dotP(List1,List2)  \|  dotP(Vector1,Vector2)` | `dotP({1,2,3},{4,5,6})` → `32` | matrixfähig | `functions/matrices.py:dot_p` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `eigVc` | `eigVc(squareMatrix)` | `eigVc(m)` → `[[0.622466,-0.53223][0.782647,0.8466]]` | immer dezimal; matrixfähig | `functions/matrices.py:eig_vc` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `eigVl` | `eigVl(squareMatrix)` | `eigVl([2,0;0,3])` → `{3.,2.}` | immer dezimal; matrixfähig | `functions/matrices.py:eig_vl` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `identity` | `identity(Integer)` | `identity(2)` → `[[1,0][0,1]]` | – | `functions/matrices.py:identity` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `LU` | `LU Matrix,lMatrix,uMatrix,pMatrix[,Tol]` | `LU m,l1,u1,p1 : u1` → `[[4,3][0,-3/2]]` | ohne Klammern; Variablen-Argument | `functions/matrices.py:lu_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `mRow` | `mRow(Expr,Matrix,Index)` | `mRow(2,[1,2;3,4],1)` → `[[2,4][3,4]]` | matrixfähig | `functions/matrices.py:m_row` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `mRowAdd` | `mRowAdd(Expr,Matrix,Index1,Index2)` | `mRowAdd(2,[1,2;3,4],1,2)` → `[[1,2][5,8]]` | matrixfähig | `functions/matrices.py:m_row_add` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `newMat` | `newMat(numRows,numColumns)` | `newMat(2,2)` → `[[0,0][0,0]]` | – | `functions/matrices.py:new_mat` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `norm` | `norm(Matrix)  \|  norm(Vector)` | `norm([3,4])` → `5` | matrixfähig | `functions/matrices.py:norm_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `QR` | `QR Matrix,qMatrix,rMatrix[,Tol]` | `QR m,q1,r1 : r1` → `[[2·√(13),15·√(13)/13][0,3·√(13)/13]]` | ohne Klammern; Variablen-Argument | `functions/matrices.py:qr_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `ref` | `ref(Matrix[,Tol])` | `ref([1,2;3,4])` → `[[1,4/3][0,1]]` | matrixfähig | `functions/matrices.py:ref_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `rowAdd` | `rowAdd(Matrix,rIndex1,rIndex2)` | `rowAdd([1,2;3,4],1,2)` → `[[1,2][4,6]]` | matrixfähig | `functions/matrices.py:row_add` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `rowDim` | `rowDim(Matrix)` | `rowDim([1,2,3;4,5,6])` → `2` | matrixfähig | `functions/matrices.py:row_dim` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `rowNorm` | `rowNorm(Matrix)` | `rowNorm([1,-2;3,4])` → `7` | matrixfähig | `functions/matrices.py:row_norm` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `rowSwap` | `rowSwap(Matrix,rIndex1,rIndex2)` | `rowSwap([1,2;3,4],1,2)` → `[[3,4][1,2]]` | matrixfähig | `functions/matrices.py:row_swap` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `rref` | `rref(Matrix[,Tol])` | `rref([1,2,3;4,5,6])` → `[[1,0,-1][0,1,2]]` | matrixfähig | `functions/matrices.py:rref_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `simult` | `simult(coeffMatrix,constVector[,Tol])` | `simult([1,2;3,4],[1;-1])` → `[[-3][2]]` | matrixfähig | `functions/matrices.py:simult_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `subMat` | `subMat(Matrix[,startRow][,startCol][,endRow][,endCol])` | `subMat([1,2,3;4,5,6;7,8,9],2,2)` → `[[5,6][8,9]]` | matrixfähig | `functions/matrices.py:sub_mat` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `trace` | `trace(squareMatrix)` | `trace([1,2;3,4])` → `5` | matrixfähig | `functions/matrices.py:trace_` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `unitV` | `unitV(Vector)` | `unitV([3,4])` → `[3/5,4/5]` | matrixfähig | `functions/matrices.py:unit_v` | Server (SymPy/SciPy) | getestet | `test_parity.py` |

### Statistik und Verteilungen (25)

| Befehl | Syntax | Beispiel → Ergebnis | Sonderfälle | complex_calc | PocketCAS | Status | Test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `binomCdf` | `binomCdf(n,p[,lowBound],upBound)` | `binomCdf(20,0.1,3)` → `0.867047` | immer dezimal; wirkt auf Listen | `functions/stats.py:binom_cdf` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `binomPdf` | `binomPdf(n,p[,XVal])` | `binomPdf(3,0.5)` → `{0.125,0.375,0.375,0.125}` | immer dezimal; wirkt auf Listen | `functions/stats.py:binom_pdf` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `geomCdf` | `geomCdf(p,lowBound,upBound)` | `geomCdf(0.5,1,3)` → `0.875` | immer dezimal | `functions/stats.py:geom_cdf` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `geomPdf` | `geomPdf(p,XVal)` | `geomPdf(0.5,2)` → `0.25` | immer dezimal; wirkt auf Listen | `functions/stats.py:geom_pdf` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `invBinom` | `invBinom(CumulativeProb,NumTrials,Prob[,OutputForm])` | `invBinom(0.77,30,1/6)` → `6.` | immer dezimal | `functions/stats.py:inv_binom` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `invNorm` | `invNorm(Area[,μ[,σ]])` | `invNorm(0.975)` → `1.95996` | immer dezimal; wirkt auf Listen | `functions/stats.py:inv_norm` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `invt` | `invt(Area,df)` | `invt(0.95,24)` → `1.71088` | immer dezimal; wirkt auf Listen | `functions/stats.py:inv_t` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `max` | `max(List) or max(Expr1,Expr2)` | `max({1,5,3})` → `5` | – | `functions/stats.py:max_` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `mean` | `mean(List[,freqList])` | `mean({1,2,3,4})` → `5/2` | – | `functions/stats.py:mean_` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `median` | `median(List[,freqList])` | `median({5,1,3,2})` → `5/2` | – | `functions/stats.py:median_` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `min` | `min(List) or min(Expr1,Expr2)` | `min({1,5,3})` → `1` | – | `functions/stats.py:min_` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `normCdf` | `normCdf(lowBound,upBound[,μ[,σ]])` | `normCdf(-1,1)` → `0.682689` | immer dezimal; wirkt auf Listen | `functions/stats.py:norm_cdf` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `normPdf` | `normPdf(XVal[,μ[,σ]])` | `normPdf(0)` → `0.398942` | immer dezimal; wirkt auf Listen | `functions/stats.py:norm_pdf` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `poissCdf` | `poissCdf(λ,lowBound,upBound)` | `poissCdf(3,0,2)` → `0.42319` | immer dezimal; wirkt auf Listen | `functions/stats.py:poiss_cdf` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `poissPdf` | `poissPdf(λ,XVal)` | `poissPdf(3,2)` → `0.224042` | immer dezimal; wirkt auf Listen | `functions/stats.py:poiss_pdf` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `product` | `product(List[,Start[,End]])` | `product({1,2,3,4})` → `24` | – | `functions/stats.py:product_` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `stDevPop` | `stDevPop(List[,freqList])` | `stDevPop({2,4,4,4,5,5,7,9})` → `2` | – | `functions/stats.py:stdev_pop` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `stDevSamp` | `stDevSamp(List[,freqList])` | `stDevSamp({2,4,4,4,5,5,7,9})` → `4·√(14)/7` | – | `functions/stats.py:stdev_samp` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `sum` | `sum(List[,Start[,End]])` | `sum({1,2,3})` → `6` | – | `functions/stats.py:sum_` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `tCdf` | `tCdf(lowBound,upBound,df)` | `tCdf(-∞,2.228,10)` → `0.974994` | immer dezimal; wirkt auf Listen | `functions/stats.py:t_cdf` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `tPdf` | `tPdf(XVal,df)` | `tPdf(0,1)` → `0.31831` | immer dezimal; wirkt auf Listen | `functions/stats.py:t_pdf` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `varPop` | `varPop(List[,freqList])` | `varPop({1,2,3,4})` → `5/4` | – | `functions/stats.py:var_pop` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `varSamp` | `varSamp(List[,freqList])` | `varSamp({1,2,3,4})` → `5/3` | – | `functions/stats.py:var_samp` | beide (offline numerisch mit math.js) | getestet | `test_parity.py` |
| `χ²Cdf` | `χ²Cdf(lowBound,upBound,df)` | `χ²Cdf(0,3.841,1)` → `0.949986` | immer dezimal; wirkt auf Listen; Alias: chi2Cdf | `functions/stats.py:chi2_cdf` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `χ²Pdf` | `χ²Pdf(XVal,df)` | `χ²Pdf(2,3)` → `0.207554` | immer dezimal; wirkt auf Listen; Alias: chi2Pdf | `functions/stats.py:chi2_pdf` | Server (SymPy/SciPy) | getestet | `test_parity.py` |

### Konfidenzintervalle und Tests (26)

| Befehl | Syntax | Beispiel → Ergebnis | Sonderfälle | complex_calc | PocketCAS | Status | Test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `ANOVA` | `ANOVA List1,List2[,List3,…,List20][,Flag]` | `ANOVA {1,2,3},{2,3,4},{5,6,7}` → `"Title"       "ANOVA" ; "F"           1…` | ohne Klammern; immer dezimal | `functions/stattests.py:anova` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `FCdf` | `FCdf(lowBound,upBound,dfNumer,dfDenom)` | `FCdf(0,2,3,4)` → `0.743613` | immer dezimal; wirkt auf Listen | `functions/stattests.py:f_cdf` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `FiveNumSummary` | `FiveNumSummary X[,Freq]` | `FiveNumSummary a : stat.MedianX` → `3.5` | ohne Klammern; immer dezimal | `functions/stattests.py:five_num` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `FPdf` | `FPdf(XVal,dfNumer,dfDenom)` | `FPdf(1,2,3)` → `0.278855` | immer dezimal; wirkt auf Listen | `functions/stattests.py:f_pdf` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `FTest_2Samp` | `FTest_2Samp List1,List2[,Freq1[,Freq2[,Hypoth]]]  \|  FTes…` | `FTest_2Samp a,b : stat.F` → `0.244635` | ohne Klammern; immer dezimal | `functions/stattests.py:f_test_2samp` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `invBinomN` | `invBinomN(CumulativeProb,Prob,NumSuccess[,OutputForm])` | `invBinomN(0.1,0.5,2)` → `9.` | immer dezimal | `functions/stattests.py:inv_binom_n` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `invF` | `invF(Area,dfNumer,dfDenom)` | `invF(0.95,2,10)` → `4.10282` | immer dezimal; wirkt auf Listen | `functions/stattests.py:inv_f` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `invχ²` | `invχ²(Area,df)` | `invχ²(0.95,1)` → `3.84146` | immer dezimal; wirkt auf Listen; Alias: invChi2 | `functions/stattests.py:inv_chi2` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `LinRegtIntervals` | `LinRegtIntervals X,Y[,F[,0[,CLev]]]  \|  LinRegtIntervals …` | `LinRegtIntervals a,b : stat.b` → `2.02` | ohne Klammern; immer dezimal | `functions/stattests.py:lin_reg_t_intervals` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `LinRegtTest` | `LinRegtTest X,Y[,Freq[,Hypoth]]` | `LinRegtTest {1,2,3,4,5},{2,4,5,4,5}` → `"Title"          "Linear Reg t Test" ; …` | ohne Klammern; immer dezimal | `functions/stattests.py:lin_reg_t_test` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `OneVar` | `OneVar List[,freqList]` | `OneVar {1,2,3,4,5}` → `"Title"           "One-Variable Statist…` | ohne Klammern; immer dezimal | `functions/intervals.py:one_var` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `tInterval` | `tInterval x̄,sx,n[,CLevel]  \|  tInterval List[,Freq[,CLev…` | `tInterval {1,2,3,4,5}` → `"Title"           "t Interval" ; "CLowe…` | ohne Klammern; immer dezimal | `functions/intervals.py:t_interval` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `tInterval_2Samp` | `tInterval_2Samp List1,List2[,Freq1[,Freq2[,CLevel[,Pooled…` | `tInterval_2Samp a,b : stat.CLower` → `-7.58906` | ohne Klammern; immer dezimal | `functions/stattests.py:t_interval_2samp` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `tTest` | `tTest μ0,List[,Freq[,Hypoth]]  \|  tTest μ0,x̄,sx,n[,Hypot…` | `tTest 100,105,15,30,1` → `"Title"          "t Test" ; "Alternate …` | ohne Klammern; immer dezimal | `functions/stattests.py:t_test` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `tTest_2Samp` | `tTest_2Samp List1,List2[,Freq1[,Freq2[,Hypoth[,Pooled]]]]…` | `tTest_2Samp a,b : stat.t` → `-2.06067` | ohne Klammern; immer dezimal | `functions/stattests.py:t_test_2samp` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `TwoVar` | `TwoVar X,Y[,Freq]` | `TwoVar a,b : stat.r` → `0.999105` | ohne Klammern; immer dezimal | `functions/stattests.py:two_var` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `zInterval` | `zInterval σ,x̄,n[,CLevel]  \|  zInterval σ,List[,Freq[,CLe…` | `zInterval 15,100,25` → `"Title"           "z Interval" ; "CLowe…` | ohne Klammern; immer dezimal | `functions/intervals.py:z_interval` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `zInterval_1Prop` | `zInterval_1Prop x,n[,CLevel]` | `zInterval_1Prop 60,100` → `"Title"           "1-Prop z Interval" ;…` | ohne Klammern; immer dezimal | `functions/stattests.py:z_interval_1prop` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `zInterval_2Prop` | `zInterval_2Prop x1,n1,x2,n2[,CLevel]` | `zInterval_2Prop 40,100,30,100` → `"Title"           "2-Prop z Interval" ;…` | ohne Klammern; immer dezimal | `functions/stattests.py:z_interval_2prop` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `zInterval_2Samp` | `zInterval_2Samp σ1,σ2,List1,List2[,Freq1[,Freq2[,CLevel]]…` | `zInterval_2Samp 2,3,a,b : stat.CLower` → `-6.43499` | ohne Klammern; immer dezimal | `functions/stattests.py:z_interval_2samp` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `zTest` | `zTest μ0,σ,List[,Freq[,Hypoth]]  \|  zTest μ0,σ,x̄,n[,Hypo…` | `zTest 100,15,105,30,1` → `"Title"          "z Test" ; "Alternate …` | ohne Klammern; immer dezimal | `functions/stattests.py:z_test` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `zTest_1Prop` | `zTest_1Prop p0,x,n[,Hypoth]` | `zTest_1Prop 0.5,60,100` → `"Title"          "1-Prop z Test" ; "Alt…` | ohne Klammern; immer dezimal | `functions/stattests.py:z_test_1prop` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `zTest_2Prop` | `zTest_2Prop x1,n1,x2,n2[,Hypoth]` | `zTest_2Prop 40,100,30,100 : stat.z` → `1.4825` | ohne Klammern; immer dezimal | `functions/stattests.py:z_test_2prop` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `zTest_2Samp` | `zTest_2Samp σ1,σ2,List1,List2[,Freq1[,Freq2[,Hypoth]]]  \|…` | `zTest_2Samp 2,3,a,b : stat.z` → `-2.41175` | ohne Klammern; immer dezimal | `functions/stattests.py:z_test_2samp` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `χ²2way` | `χ²2way obsMatrix` | `chi22way [10,20;30,40]` → `"Title"    "χ² 2-way" ; "χ²"       0.79…` | ohne Klammern; immer dezimal; Alias: chi22way | `functions/stattests.py:chi2_2way` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `χ²GOF` | `χ²GOF obsList,expList,df` | `χ²GOF {10,20,30},{20,20,20},2` → `"Title"     "χ² GOF" ; "χ²"        10. …` | ohne Klammern; immer dezimal; Alias: chi2GOF | `functions/stattests.py:chi2_gof` | Server (SymPy/SciPy) | getestet | `test_parity.py` |

### Regression (13)

| Befehl | Syntax | Beispiel → Ergebnis | Sonderfälle | complex_calc | PocketCAS | Status | Test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `CubicReg` | `CubicReg X,Y[,Freq]` | `CubicReg {0,1,2,3,4},{1,2,9,28,65}` → `"Title"   "Cubic Regression" ; "RegEqn"…` | ohne Klammern; immer dezimal | `functions/regression.py:cubic_reg` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `ExpReg` | `ExpReg X,Y[,Freq]` | `ExpReg {0,1,2,3},{3,6,12,24}` → `"Title"       "Exponential Regression" …` | ohne Klammern; immer dezimal | `functions/regression.py:exp_reg` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `LinRegBx` | `LinRegBx X,Y[,Freq]` | `LinRegBx a,b : stat.b` → `2.02` | ohne Klammern; immer dezimal | `functions/regression.py:lin_reg_bx` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `LinRegMx` | `LinRegMx X,Y[,Freq]` | `LinRegMx {1,2,3,4},{2,4,6,8}` → `"Title"   "Linear Regression (mx+b)" ; …` | ohne Klammern; immer dezimal | `functions/regression.py:lin_reg_mx` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `LnReg` | `LnReg X,Y[,Freq]` | `LnReg a,b : stat.b` → `5.49257` | ohne Klammern; immer dezimal | `functions/regression.py:ln_reg` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `Logistic` | `Logistic X,Y[,Freq]` | `Logistic a,b : stat.c` → `15.5141` | ohne Klammern; immer dezimal | `functions/regression.py:logistic_reg` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `LogisticD` | `LogisticD X,Y[,[Iterations],[Freq]]` | `LogisticD a,b : stat.c` → `46626.1` | ohne Klammern; immer dezimal | `functions/regression.py:logistic_d_reg` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `MedMed` | `MedMed X,Y[,Freq]` | `MedMed {1,2,3,4,5,6,7,8,9},{2,4,6,8,10,12,1…` → `"Title"   "Median-Median Line" ; "RegEq…` | ohne Klammern; immer dezimal | `functions/regression.py:med_med` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `MultReg` | `MultReg Y,X1[,X2[,X3,…[,X10]]]` | `y1:={1,3,4,7,8,12} : x1:={1,2,3,4,5,6} : x2…` → `2.5` | ohne Klammern; immer dezimal | `functions/regression.py:mult_reg` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `PowerReg` | `PowerReg X,Y[,Freq]` | `PowerReg {1,2,3,4},{2,8,18,32}` → `"Title"       "Power Regression" ; "Reg…` | ohne Klammern; immer dezimal | `functions/regression.py:power_reg` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `QuadReg` | `QuadReg X,Y[,Freq]` | `QuadReg {0,1,2,3,4},{1,2,5,10,17}` → `"Title"   "Quadratic Regression" ; "Reg…` | ohne Klammern; immer dezimal | `functions/regression.py:quad_reg` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `QuartReg` | `QuartReg X,Y[,Freq]` | `QuartReg a,b : stat.RegEqn(2)` → `3.99722` | ohne Klammern; immer dezimal | `functions/regression.py:quart_reg` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `SinReg` | `SinReg X,Y[,Iterations][,Period]` | `t1:={0,1,2,3,4,5,6,7} : s1:={0,.84,.91,.14,…` → `1.00036` | ohne Klammern; immer dezimal | `functions/regression.py:sin_reg` | Server (SymPy/SciPy) | getestet | `test_parity.py` |

### Finanzmathematik (15)

| Befehl | Syntax | Beispiel → Ergebnis | Sonderfälle | complex_calc | PocketCAS | Status | Test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `amortTbl` | `amortTbl(NPmt,N,I,PV,[Pmt],[FV],[PpY],[CpY],[PmtAt],[roun…` | `amortTbl(3,60,10,5000,,,12,12)` → `[[1.,-41.67,-64.57,4935.43][2.,-41.13,-…` | immer dezimal | `functions/finance.py:amort_tbl` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `bal` | `bal(NPmt,N,I,PV,[Pmt],[FV],[PpY],[CpY],[PmtAt],[roundValu…` | `bal(3,60,10,5000,,,12,12)` → `4804.67` | immer dezimal | `functions/finance.py:bal_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `dbd` | `dbd(date1,date2)` | `dbd(12.3121,1.0122)` → `1.` | – | `functions/finance.py:dbd_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `eff` | `eff(nominalRate,CpY)` | `eff(10,12)` → `10.4713` | immer dezimal | `functions/finance.py:eff_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `irr` | `irr(CF0,CFList[,CFFreq])` | `irr(-1000,{300,400,500})` → `8.89634` | immer dezimal | `functions/finance.py:irr_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `mirr` | `mirr(financeRate,reinvestRate,CF0,CFList[,CFFreq])` | `mirr(5,10,-1000,{400,500,600})` → `17.7834` | immer dezimal | `functions/finance.py:mirr_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `nom` | `nom(effectiveRate,CpY)` | `nom(10.471307,12)` → `10.` | immer dezimal | `functions/finance.py:nom_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `npv` | `npv(InterestRate,CFO,CFList[,CFFreq])` | `npv(10,-1000,{300,400,500})` → `-21.0368` | immer dezimal | `functions/finance.py:npv_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `tvmFV` | `tvmFV(N,I,PV,Pmt,[PpY],[CpY],[PmtAt])` | `tvmFV(10,5,-1000,0)` → `1628.89` | immer dezimal | `functions/finance.py:tvm_fv` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `tvmI` | `tvmI(N,PV,Pmt,FV,[PpY],[CpY],[PmtAt])` | `tvmI(10,-1000,0,2000)` → `7.17735` | immer dezimal | `functions/finance.py:tvm_i` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `tvmN` | `tvmN(I,PV,Pmt,FV,[PpY],[CpY],[PmtAt])` | `tvmN(5,-1000,0,2000)` → `14.2067` | immer dezimal | `functions/finance.py:tvm_n` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `tvmPmt` | `tvmPmt(N,I,PV,FV,[PpY],[CpY],[PmtAt])` | `tvmPmt(60,10,5000,0,12,12)` → `-106.235` | immer dezimal | `functions/finance.py:tvm_pmt` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `tvmPV` | `tvmPV(N,I,Pmt,FV,[PpY],[CpY],[PmtAt])` | `tvmPV(10,5,0,1628.89)` → `-999.997` | immer dezimal | `functions/finance.py:tvm_pv` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `ΣInt` | `ΣInt(NPmt1,NPmt2,N,I,PV,…)  \|  ΣInt(NPmt1,NPmt2,amortTabl…` | `ΣInt(1,12,60,5,10000,-188.71,12,12)` → `-458.98` | immer dezimal; Alias: sumInt | `functions/finance.py:sum_int` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `ΣPrn` | `ΣPrn(NPmt1,NPmt2,N,I,PV,…)  \|  ΣPrn(NPmt1,NPmt2,amortTabl…` | `ΣPrn(1,12,60,5,10000,-188.71,12,12)` → `-1805.54` | immer dezimal; Alias: sumPrn | `functions/finance.py:sum_prn` | Server (SymPy/SciPy) | getestet | `test_parity.py` |

### Zufall (8)

| Befehl | Syntax | Beispiel → Ergebnis | Sonderfälle | complex_calc | PocketCAS | Status | Test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `rand` | `rand([#Trials])` | `RandSeed 1 : rand()` → `0.134364` | immer dezimal | `functions/randoms.py:rand_` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `randBin` | `randBin(n,p[,#Trials])` | `RandSeed 1 : randBin(10,0.5)` → `6.` | – | `functions/randoms.py:rand_bin` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `randInt` | `randInt(lowBound,upBound[,#Trials])` | `RandSeed 1 : randInt(1,6)` → `2` | – | `functions/randoms.py:rand_int` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `randMat` | `randMat(numRows,numColumns)` | `RandSeed 1 : randMat(2,2)` → `[[-5,9][-7,-1]]` | – | `functions/randoms.py:rand_mat` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `randNorm` | `randNorm(μ,σ[,#Trials])` | `RandSeed 1 : randNorm(0,1)` → `1.28818` | immer dezimal | `functions/randoms.py:rand_norm` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `randPoly` | `randPoly(Var,Order)` | `RandSeed 1 : randPoly(x,2)` → `-5·x^2+9·x-7` | Variablen-Argument | `functions/randoms.py:rand_poly` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `randSamp` | `randSamp(List,#Trials[,noRepl])` | `RandSeed 1 : randSamp({1,2,3},2)` → `{1,3}` | – | `functions/randoms.py:rand_samp` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `RandSeed` | `RandSeed Number` | `RandSeed 1` → `Done` | ohne Klammern | `functions/randoms.py:rand_seed` | Server (SymPy/SciPy) | getestet | `test_parity.py` |

### Einheiten (2)

| Befehl | Syntax | Beispiel → Ergebnis | Sonderfälle | complex_calc | PocketCAS | Status | Test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `tmpCnv` | `tmpCnv(Expr_°tempUnit, _°tempUnit2)` | `tmpCnv(100_°C,_°F)` → `212·_°f` | – | `functions/units.py:tmp_cnv` | Server (SymPy/SciPy) | getestet | `test_parity.py` |
| `ΔtmpCnv` | `ΔtmpCnv(Expr_°tempUnit, _°tempUnit2)` | `ΔtmpCnv(10_°C,_°F)` → `18·_°f` | – | `functions/units.py:delta_tmp_cnv` | Server (SymPy/SciPy) | getestet | `test_parity.py` |

### Programmierung (23)

| Befehl | Syntax | Beispiel → Ergebnis | Sonderfälle | complex_calc | PocketCAS | Status | Test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `ClearAZ` | `ClearAZ` | `a:=1 : ClearAZ : a` → `a` | ohne Klammern | `functions/programming.py:clear_az` | Server (Sandbox mit Limits) | getestet | `test_parity.py` |
| `Disp` | `Disp exprOrString1[,exprOrString2]…` | `Disp` → `Done` | ohne Klammern | `functions/programming.py:disp` | Server (Sandbox mit Limits) | getestet | `test_parity.py` |
| `DispAt` | `DispAt lineNumber,exprOrString1[,exprOrString2]…` | `DispAt 1,"Hi"` → `Done` | ohne Klammern | `functions/programming.py:disp_at` | Server (Sandbox mit Limits) | getestet | `test_parity.py` |
| `eval` | `eval(Expr)` | `eval(1+1)` → `"2"` | – | `functions/programming.py:eval_` | Server (Sandbox mit Limits) | getestet | `test_parity.py` |
| `Get` | `Get [promptString,]var[,statusVar]` | nicht ausführbar: braucht Hub-Hardware | ohne Klammern; Argument unausgewertet | `functions/programming.py:command` | Server (Sandbox mit Limits) | umgesetzt | – |
| `getKey` | `getKey([0\|1])` | `getKey()` → `""` | – | `functions/programming.py:get_key` | Server (Sandbox mit Limits) | getestet | `test_parity.py` |
| `getLangInfo` | `getLangInfo()` | `getLangInfo()` → `"en"` | – | `functions/programming.py:get_lang_info` | Server (Sandbox mit Limits) | getestet | `test_parity.py` |
| `getLockInfo` | `getLockInfo(Var)` | `a:=1 : getLockInfo(a)` → `0` | Variablen-Argument | `functions/programming.py:get_lock_info` | Server (Sandbox mit Limits) | getestet | `test_parity.py` |
| `getMode` | `getMode(ModeNameInteger)  \|  getMode(0)` | `getMode(2)` → `1` | – | `functions/programming.py:get_mode` | Server (Sandbox mit Limits) | getestet | `test_parity.py` |
| `getPlatform` | `getPlatform()` | `getPlatform()` → `"dt"` | – | `functions/programming.py:get_platform` | Server (Sandbox mit Limits) | getestet | `test_parity.py` |
| `GetStr` | `GetStr [promptString,]var[,statusVar]` | nicht ausführbar: braucht Hub-Hardware | ohne Klammern; Argument unausgewertet | `functions/programming.py:command` | Server (Sandbox mit Limits) | umgesetzt | – |
| `getType` | `getType(var)` | `getType(v)` → `"NONE"` | Variablen-Argument | `functions/programming.py:get_type` | Server (Sandbox mit Limits) | getestet | `test_parity.py` |
| `getVarInfo` | `getVarInfo()` | `a:=1 : getVarInfo()` → `["a","NUM","0","UNLOCKED"]` | – | `functions/programming.py:get_var_info` | Server (Sandbox mit Limits) | getestet | `test_parity.py` |
| `libShortcut` | `libShortcut(LibNameString,ShortcutNameString[,LibPrivFlag…` | braucht eine geladene Bibliothek | – | `functions/programming.py:lib_shortcut` | Server (Sandbox mit Limits) | umgesetzt | – |
| `Lock` | `Lock Var1[,Var2]…` | `a:=1 : Lock a : getLockInfo(a)` → `1` | ohne Klammern; Variablen-Argument | `functions/programming.py:lock_` | Server (Sandbox mit Limits) | getestet | `test_parity.py` |
| `RefreshProbeVars` | `RefreshProbeVars` | nicht ausführbar: braucht Vernier-Sensor | ohne Klammern; Argument unausgewertet | `functions/programming.py:command` | Server (Sandbox mit Limits) | umgesetzt | – |
| `Request` | `Request promptString,var[,DispFlag]` | `Request "x?",v : v` → `5` | ohne Klammern; Variablen-Argument | `functions/programming.py:request` | Server (Sandbox mit Limits) | getestet | `test_parity.py` |
| `RequestStr` | `RequestStr promptString,var[,DispFlag]` | `RequestStr "s?",v : v` → `"5"` | ohne Klammern; Variablen-Argument | `functions/programming.py:request_str` | Server (Sandbox mit Limits) | getestet | `test_parity.py` |
| `Send` | `Send exprOrString1[,exprOrString2]…` | nicht ausführbar: braucht Hub-Hardware | ohne Klammern; Argument unausgewertet | `functions/programming.py:command` | Server (Sandbox mit Limits) | umgesetzt | – |
| `setMode` | `setMode(ModeNameInteger,SettingInteger)  \|  setMode(list)` | `setMode(2,2)` → `1` | – | `functions/programming.py:set_mode` | Server (Sandbox mit Limits) | getestet | `test_parity.py` |
| `Text` | `Text promptString[,DispFlag]` | `v:="text"` → `"text"` | ohne Klammern | `functions/programming.py:text_` | Server (Sandbox mit Limits) | getestet | `test_parity.py` |
| `unLock` | `unLock Var1[,Var2]…` | `a:=1 : Lock a : unLock a : getLockInfo(a)` → `0` | ohne Klammern; Variablen-Argument | `functions/programming.py:unlock_` | Server (Sandbox mit Limits) | getestet | `test_parity.py` |
| `Wait` | `Wait timeInSeconds` | `Wait 0` → `Done` | ohne Klammern | `functions/programming.py:wait_` | Server (Sandbox mit Limits) | getestet | `test_parity.py` |

### Zeichnen (17)

| Befehl | Syntax | Beispiel → Ergebnis | Sonderfälle | complex_calc | PocketCAS | Status | Test |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `Clear` | `Clear [x,y,width,height]` | `Clear` → `Done` | ohne Klammern | `functions/draw.py:clear_` | Server, Zeichnung im Client-Canvas | getestet | `test_parity.py` |
| `DrawArc` | `DrawArc x,y,width,height,startAngle,arcAngle` | `DrawArc 10,10,50,50,0,90` → `Done` | ohne Klammern | `functions/draw.py:draw_arc` | Server, Zeichnung im Client-Canvas | getestet | `test_parity.py` |
| `DrawCircle` | `DrawCircle x,y,radius` | `DrawCircle 50,50,20` → `Done` | ohne Klammern | `functions/draw.py:draw_circle` | Server, Zeichnung im Client-Canvas | getestet | `test_parity.py` |
| `DrawLine` | `DrawLine x1,y1,x2,y2` | `DrawLine 0,0,50,50` → `Done` | ohne Klammern | `functions/draw.py:draw_line` | Server, Zeichnung im Client-Canvas | getestet | `test_parity.py` |
| `DrawPoly` | `DrawPoly xlist,ylist  \|  DrawPoly x1,y1,x2,y2,…` | `DrawPoly {0,50,50},{0,0,50}` → `Done` | ohne Klammern | `functions/draw.py:draw_poly` | Server, Zeichnung im Client-Canvas | getestet | `test_parity.py` |
| `DrawRect` | `DrawRect x,y,width,height` | `DrawRect 5,5,40,20` → `Done` | ohne Klammern | `functions/draw.py:draw_rect` | Server, Zeichnung im Client-Canvas | getestet | `test_parity.py` |
| `DrawText` | `DrawText x,y,exprOrString1[,exprOrString2]…` | `DrawText 10,20,"Hi"` → `Done` | ohne Klammern | `functions/draw.py:draw_text` | Server, Zeichnung im Client-Canvas | getestet | `test_parity.py` |
| `FillArc` | `FillArc x,y,width,height,startAngle,arcAngle` | `FillArc 10,10,50,50,0,90` → `Done` | ohne Klammern | `functions/draw.py:fill_arc` | Server, Zeichnung im Client-Canvas | getestet | `test_parity.py` |
| `FillCircle` | `FillCircle x,y,radius` | `FillCircle 50,50,20` → `Done` | ohne Klammern | `functions/draw.py:fill_circle` | Server, Zeichnung im Client-Canvas | getestet | `test_parity.py` |
| `FillPoly` | `FillPoly xlist,ylist  \|  FillPoly x1,y1,x2,y2,…` | `FillPoly {0,50,50},{0,0,50}` → `Done` | ohne Klammern | `functions/draw.py:fill_poly` | Server, Zeichnung im Client-Canvas | getestet | `test_parity.py` |
| `FillRect` | `FillRect x,y,width,height` | `FillRect 5,5,40,20` → `Done` | ohne Klammern | `functions/draw.py:fill_rect` | Server, Zeichnung im Client-Canvas | getestet | `test_parity.py` |
| `PaintBuffer` | `PaintBuffer` | `PaintBuffer` → `Done` | ohne Klammern | `functions/draw.py:paint_buffer` | Server, Zeichnung im Client-Canvas | getestet | `test_parity.py` |
| `PlotXY` | `PlotXY x,y,shape` | `PlotXY 10,10,1` → `Done` | ohne Klammern | `functions/draw.py:plot_xy` | Server, Zeichnung im Client-Canvas | getestet | `test_parity.py` |
| `SetColor` | `SetColor Red-value,Green-value,Blue-value` | `SetColor 255,0,0` → `Done` | ohne Klammern | `functions/draw.py:set_color` | Server, Zeichnung im Client-Canvas | getestet | `test_parity.py` |
| `SetPen` | `SetPen thickness,style` | `SetPen 1,1` → `Done` | ohne Klammern | `functions/draw.py:set_pen` | Server, Zeichnung im Client-Canvas | getestet | `test_parity.py` |
| `SetWindow` | `SetWindow xMin,xMax,yMin,yMax` | `SetWindow 0,10,0,10` → `Done` | ohne Klammern | `functions/draw.py:set_window` | Server, Zeichnung im Client-Canvas | getestet | `test_parity.py` |
| `UseBuffer` | `UseBuffer` | `UseBuffer` → `Done` | ohne Klammern | `functions/draw.py:use_buffer` | Server, Zeichnung im Client-Canvas | getestet | `test_parity.py` |
