"""Von der LaTeX-Ausgabe zum bearbeitbaren Ausdruck: Zeilen trennen, übersetzen, Befehl erkennen."""

from dataclasses import dataclass, field

from cas.engine.functions import lookup_builtin

from .latex import LatexError, join_lines, latex_to_expression, split_command, split_lines

# Aus dem Eval (docs/OCR_SPIKE.md): richtige Erkennungen hatten Score ≥ 0.96,
# Fehlerkennungen meist 0.5–0.9. Sehr lange Ausgaben sind fast immer Wiederholungsschleifen.
LOW_SCORE = 0.85
MAX_PLAUSIBLE_LATEX = 300

# Befehle, die man auf dem Papier um eine Aufgabe schreibt und die vorgewählt werden.
# Funktionen wie ln(x) oder sin(x) gehören dagegen zum Ausdruck.
PRESELECT = {
    "solve", "csolve", "nsolve", "zeros", "czeros", "factor", "cfactor", "expand", "d", "∫",
    "limit", "taylor", "propfrac", "comdenom", "fmin", "fmax", "desolve", "tangentline",
    "normalline", "arclen", "polyroots", "linsolve",
}


@dataclass
class ParsedRecognition:
    lines: list[str]
    expression: str
    command: str | None
    warnings: list[str] = field(default_factory=list)


def _is_function(word: str) -> bool:
    return lookup_builtin(word) is not None


def _command_name(word: str) -> str | None:
    spec = lookup_builtin(word)
    return spec.name if spec is not None and spec.name.lower() in PRESELECT else None


def parse_latex(latex: str, score: float | None = None) -> ParsedRecognition:
    warnings: list[str] = []
    lines = split_lines(latex)
    expressions: list[str] = []
    for line in lines:
        try:
            expressions.append(latex_to_expression(line, _is_function))
        except LatexError as error:
            warnings.append(f"{error} Bitte den Ausdruck prüfen.")
            expressions.append(line)  # Roh-LaTeX stehen lassen, der Nutzer korrigiert

    command, expression = split_command(join_lines(expressions), lambda w: _command_name(w) is not None)
    if command:
        command = _command_name(command)
    if not expression:
        warnings.append("Es wurde keine Formel erkannt. Schreib deutlicher oder schneide enger zu.")
    elif (score is not None and score < LOW_SCORE) or len(latex) > MAX_PLAUSIBLE_LATEX:
        warnings.append("Die Erkennung ist unsicher. Bitte den Ausdruck genau prüfen.")
    return ParsedRecognition(lines=lines, expression=expression, command=command, warnings=warnings)
