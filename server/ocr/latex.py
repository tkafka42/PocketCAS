"""LaTeX aus Pix2Text in die Eingabe-Syntax des Rechenkerns übersetzen.

Beispiel: ``\\frac{x^{2}}{2}-\\mathrm{x}=0`` → ``(x^2)/2-x=0``

Der Rechenkern versteht dieselbe Schreibweise wie das Tastenfeld (wie am CAS-Rechner),
deshalb entsteht hier Text und kein SymPy-Objekt. Geparst wird später im Rechenkern,
mit allen Prüfungen und Fehlermeldungen, die auch für getippte Eingaben gelten.
"""

import re
from collections.abc import Callable

# Befehle, deren Name direkt übernommen wird (\sin → sin)
_FUNCTIONS = {
    "sin", "cos", "tan", "cot", "sec", "csc", "sinh", "cosh", "tanh",
    "arcsin", "arccos", "arctan", "ln", "log", "exp", "lim", "max", "min", "det", "gcd",
}
_INVERSE = {"arcsin": "sin⁻¹", "arccos": "cos⁻¹", "arctan": "tan⁻¹"}

_SYMBOLS = {
    "cdot": "*", "times": "*", "ast": "*", "div": "/", "pi": "π", "infty": "∞",
    "le": "≤", "leq": "≤", "leqslant": "≤", "ge": "≥", "geq": "≥", "geqslant": "≥",
    "ne": "≠", "neq": "≠", "lt": "<", "gt": ">", "to": "→", "rightarrow": "→",
    "approx": "=", "equiv": "=", "prime": "'", "circ": "°", "degree": "°",
    "{": "{", "}": "}", "%": "%", "|": "|", "vert": "|", "mid": "|", "lvert": "|", "rvert": "|",
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "Delta": "Δ", "epsilon": "ε",
    "varepsilon": "ε", "theta": "θ", "lambda": "λ", "mu": "μ", "sigma": "σ", "phi": "φ",
    "varphi": "φ", "omega": "ω", "rho": "ρ", "tau": "τ",
}

# Nur Abstände oder Schriftart: ersatzlos weglassen bzw. Inhalt übernehmen
_SPACING = {
    ",", ";", ":", "!", " ", "quad", "qquad", "displaystyle", "textstyle", "limits", "nolimits",
    "bf", "rm", "it", "sf", "tt", "cal",  # alte Schriftschalter: {\\bf 1} → 1
}
_SIZING = {"left", "right", "big", "Big", "bigg", "Bigg", "bigl", "bigr", "Bigl", "Bigr", "middle"}
_WRAPPERS = {"mathrm", "mathit", "mathbf", "mathsf", "mathtt", "boldsymbol", "operatorname", "text", "textrm", "mbox"}

_TOKEN = re.compile(r"\\[A-Za-z]+|\\.|\s+|.", re.S)


class LatexError(ValueError):
    """LaTeX lässt sich nicht übersetzen (z. B. Klammer nicht geschlossen)."""


def _tokenize(latex: str) -> list[str]:
    return [token for token in _TOKEN.findall(latex) if not token.isspace()]


def split_lines(latex: str) -> list[str]:
    """Trennt mehrzeilige Ausgaben (cases, array, aligned, \\\\) in einzelne Zeilen."""
    text = latex.strip().strip("$").strip()
    text = re.sub(r"\\begin\{array\}\s*\{[^}]*\}", "", text)
    text = re.sub(r"\\(begin|end)\{[a-zA-Z*]+\}", "", text)
    text = re.sub(r"\\left\s*\\\{|\\right\s*\.", "", text)  # große Klammer vor Gleichungssystemen
    parts = re.split(r"\\\\(?:\[[^\]]*\])?|\\newline", text)
    lines = [part.replace("&", "").strip() for part in parts]
    return [line for line in lines if line]


class _Converter:
    def __init__(self, tokens: list[str], is_function: Callable[[str], bool]):
        self.tokens = tokens
        self.pos = 0
        self.is_function = is_function

    def peek(self) -> str | None:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def take(self) -> str:
        token = self.peek()
        if token is None:
            raise LatexError("Die Erkennung ist unvollständig.")
        self.pos += 1
        return token

    def group(self) -> str:
        """Ein Argument: {…} oder ein einzelnes Zeichen."""
        if self.peek() == "{":
            self.take()
            inner = self.sequence(stop="}")
            self.take()
            return inner
        return self.atom()

    def optional(self) -> str | None:
        if self.peek() != "[":
            return None
        self.take()
        inner = self.sequence(stop="]")
        self.take()
        return inner

    def sequence(self, stop: str | None = None) -> str:
        out: list[str] = []
        letters: list[str] = []

        def flush() -> None:
            if not letters:
                return
            word = "".join(letters)
            # „sin“ bleibt sin, aber „xy“ wird x*y (in LaTeX sind Buchstaben einzelne Variablen)
            out.append(word if len(word) == 1 or self.is_function(word) else "*".join(letters))
            letters.clear()

        while (token := self.peek()) is not None and token != stop:
            if stop is None and token in "}]" and token != "]":
                raise LatexError("Klammer nicht geschlossen.")
            if len(token) == 1 and token.isalpha():
                letters.append(self.take())
                continue
            if token.startswith("\\") and token[1:] in _WRAPPERS:
                # \mathrm{xy} liefert Buchstaben, die mit der Umgebung zusammengehören
                self.take()
                inner = self.group()
                if inner.isalpha():
                    letters.extend(inner)
                    continue
                flush()
                out.append(inner)
                continue
            flush()
            out.append(self.atom())
        if stop is not None and self.peek() is None:
            raise LatexError("Klammer nicht geschlossen.")
        flush()
        return "".join(out)

    def atom(self) -> str:
        token = self.take()
        if token == "{":
            inner = self.sequence(stop="}")
            self.take()
            return inner
        if token in ("^", "_"):
            argument = self.group()
            if token == "_":
                return argument if argument.isalnum() else ""  # x_1 → x1, sonst weglassen
            if argument.strip("^() ") == "°":
                return "°"  # 38^{\\circ} → 38°
            if set(argument) == {"'"}:
                return argument  # f^{\prime}(2) → f'(2)
            return f"^{argument}" if _is_atomic(argument) else f"^({argument})"
        if not token.startswith("\\"):
            return "*" if token == "·" else token
        name = token[1:]
        if name in ("frac", "dfrac", "tfrac", "cfrac"):
            numerator, denominator = self.group(), self.group()
            return f"{_wrap(numerator)}/{_wrap(denominator)}"
        if name == "root":  # alte TeX-Schreibweise: \\root 3 \\of {27}
            index = []
            while self.peek() not in (None, "\\of"):
                index.append(self.atom())
            if self.peek() is None:
                raise LatexError("Bei der Wurzel fehlt der Radikand.")
            self.take()
            return f"root({self.group()},{''.join(index)})"
        if name == "sqrt":
            index = self.optional()
            radicand = self.group()
            return f"root({radicand},{index})" if index else f"√({radicand})"
        if name in _SIZING:
            delimiter = self.take() if self.peek() is not None else ""
            if delimiter in (".", ""):
                return ""
            return _SYMBOLS.get(delimiter[1:], delimiter) if delimiter.startswith("\\") else delimiter
        if name in _SPACING:
            return ""
        if name == "int":
            return self.integral()
        if name == "lim":
            return self.limit()
        if name in _FUNCTIONS:
            function = _INVERSE.get(name, name)
            if self.peek() == "^" and name in ("sin", "cos", "tan"):
                power = self.atom()  # \\sin^2 x → sin(x)^2
                return f"{function}({self.atom()}){power}" if self.peek() not in ("(", "\\left") else function + power
            if name == "log" and self.peek() == "_":
                self.take()
                base = self.group()
                return f"log({self.argument()},{base})"  # \\log_2(8) → log(8,2)
            if self.peek() in (None, "(", "\\left", "_"):
                return function
            return f"{function}({self.atom()})"  # \\sin x → sin(x)
        if name in _SYMBOLS:
            return _SYMBOLS[name]
        if name == "overline" or name == "vec" or name == "hat" or name == "bar":
            return self.group()
        raise LatexError(f"Das Zeichen „{token}“ kann PocketCAS nicht übernehmen.")


    def argument(self) -> str:
        """Argument einer Funktion: (…), \\left(…\\right) oder ein einzelnes Zeichen."""
        if self.peek() == "(":
            self.take()
            inner = self.sequence(stop=")")
            self.take()
            return inner
        if self.peek() == "\\left":
            self.take()
            self.take()  # öffnende Klammer
            inner = self.sequence(stop="\\right")
            self.take()
            self.take()  # schließende Klammer
            return inner
        return self.atom()

    def bounds(self) -> tuple[str | None, str | None]:
        lower = upper = None
        while self.peek() in ("_", "^"):
            if self.take() == "_":
                lower = self.group()
            else:
                upper = self.group()
        return lower, upper

    def integral(self) -> str:
        """\\int_a^b f\\,dx → ∫(f,x,a,b); ohne Grenzen → ∫(f,x)."""
        lower, upper = self.bounds()
        tokens = self.tokens
        for i in range(self.pos, len(tokens) - 1):
            if (
                tokens[i] == "d"
                and len(tokens[i + 1]) == 1
                and tokens[i + 1].isalpha()
                and (i + 2 == len(tokens) or not (len(tokens[i + 2]) == 1 and tokens[i + 2].isalpha()))
            ):
                body = _Converter(tokens[self.pos:i], self.is_function).sequence()
                variable = tokens[i + 1]
                self.pos = i + 2
                if lower is not None and upper is not None:
                    return f"∫({body},{variable},{lower},{upper})"
                return f"∫({body},{variable})"
        raise LatexError("Beim Integral fehlt das dx.")

    def limit(self) -> str:
        """\\lim_{x\\to a} f → limit(f,x,a)."""
        lower, _ = self.bounds()
        if not lower or "→" not in lower:
            raise LatexError("Beim Grenzwert fehlt „x → a“.")
        variable, point = lower.split("→", 1)
        body = self.sequence()
        return f"limit({body},{variable},{point})"


def _is_atomic(text: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-zα-ωπ]|\d+(\.\d+)?|[A-Za-z]\d*", text))


def _wrap(text: str) -> str:
    return text if _is_atomic(text) else f"({text})"


def _always_false(_: str) -> bool:
    return False


def latex_to_expression(line: str, is_function: Callable[[str], bool] = _always_false) -> str:
    """Übersetzt eine LaTeX-Zeile in die Eingabe-Syntax von PocketCAS."""
    converter = _Converter(_tokenize(line), is_function)
    text = converter.sequence()
    # e^… ist die Eulersche Zahl (im Rechenkern ist e sonst eine normale Variable)
    text = re.sub(r"(?<![A-Za-z])e\^", "ℯ^", text)
    # Dezimalkomma: {,} immer; „2,5“ nur, wenn keine Klammer Argumente trennen könnte
    text = text.replace("{,}", ".")
    if not re.search(r"[({]", text):
        text = re.sub(r"(?<=\d),(?=\d)", ".", text)
    return text


def join_lines(expressions: list[str]) -> str:
    """Mehrere Gleichungen werden zu einem System (and), sonst durch Beistrich getrennt."""
    if len(expressions) > 1 and all("=" in e for e in expressions):
        return " and ".join(expressions)
    return ", ".join(expressions)


_LEADING_COMMAND = re.compile(r"^([A-Za-z][A-Za-z0-9]*)\((.*)\)$")


def split_command(expression: str, is_command: Callable[[str], bool]) -> tuple[str | None, str]:
    """Steht ein Befehl auf dem Papier (solve(…)), wird er abgetrennt und vorgewählt."""
    match = _LEADING_COMMAND.match(expression)
    if match and is_command(match.group(1)):
        inner = match.group(2)
        depth = 0
        for char in inner:  # nur wenn die Klammer den ganzen Rest umschließt
            depth += char == "("
            depth -= char == ")"
            if depth < 0:
                return None, expression
        return match.group(1), inner
    return None, expression
