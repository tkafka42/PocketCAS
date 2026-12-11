"""LaTeX aus Pix2Text → Ausdruck. Die Eingaben sind echte Rohausgaben aus dem Eval bzw. Spike."""

import pytest

from ocr.latex import latex_to_expression, split_lines
from ocr.pipeline import parse_latex

CASES = [
    ("\\mathrm{x^{2}}-5 \\mathrm{x}+6=0", "x^2-5x+6=0"),
    ("\\frac{x^{2}}{2}-\\frac{1}{3}", "(x^2)/2-1/3"),
    ("\\sqrt[3]{x+1}=2", "root(x+1,3)=2"),
    ("\\sqrt{x}+1", "√(x)+1"),
    ("e^{2x}=5", "ℯ^(2x)=5"),
    ("2 \\cdot \\sin(\\pi x)", "2*sin(πx)"),
    ("xy+3,5", "x*y+3.5"),
    ("3{,}5x", "3.5x"),
    ("f^{\\prime}(2)=0", "f'(2)=0"),
    ("x \\leq 3", "x≤3"),
    ("\\left(x+1\\right)^{2}", "(x+1)^2"),
    ("\\sin^{2} x+\\cos^{2}x", "sin(x)^2+cos(x)^2"),
    ("\\ln x", "ln(x)"),
    ("\\log_{2}(8)", "log(8,2)"),
    ("\\int x^{2} dx", "∫(x^2,x)"),
    ("\\int_{0}^{1} x^{2} \\, d x", "∫(x^2,x,0,1)"),
    ("x_{1}+x_{2}", "x1+x2"),
    ("f(1)=0", "f(1)=0"),
]


@pytest.mark.parametrize("latex,expected", CASES)
def test_latex_to_expression(latex, expected):
    assert parse_latex(latex).expression == expected


def test_function_names_stay_together():
    assert latex_to_expression("\\mathrm{sin}(x)", lambda word: word == "sin") == "sin(x)"


def test_split_systems():
    assert split_lines("\\left\\{\\begin{array}{l}{x+y=3}\\\\ {x-y=1}\\end{array}\\right.") == ["{x+y=3}", "{x-y=1}"]
    assert parse_latex("\\begin{aligned} x+y&=3 \\\\ x-y&=1 \\end{aligned}").expression == "x+y=3 and x-y=1"


def test_limit_preselects_command():
    parsed = parse_latex("\\lim_{x \\to 0} \\frac{\\sin x}{x}")
    assert parsed.command == "limit"
    assert parsed.expression == "(sin(x))/x,x,0"


def test_functions_are_not_preselected():
    assert parse_latex("\\ln x").command is None


def test_broken_latex_keeps_raw_text_and_warns():
    parsed = parse_latex("\\frac{1}{2")
    assert parsed.expression == "\\frac{1}{2"
    assert "Klammer" in parsed.warnings[0]


def test_unknown_command_warns():
    assert parse_latex("\\oint x").warnings


def test_empty_recognition_warns():
    assert "keine Formel" in parse_latex("").warnings[0]


@pytest.mark.parametrize("latex", ["x^{2}-5x+6=0", "\\frac{x^{2}}{2}-\\frac{1}{3}", "2 \\cdot \\sin(\\pi x)", "xy+3,5",
                                   "\\int_{0}^{1} x^{2} \\, d x", "\\log_{2}(8)", "e^{2x}=5"])
def test_engine_accepts_result(client, latex):
    """Was der Übersetzer liefert, muss der Rechenkern auch verstehen."""
    response = client.post("/api/evaluate", json={"expression": parse_latex(latex).expression})
    assert response.status_code == 200, response.json()
