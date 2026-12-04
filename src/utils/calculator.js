import { create, all } from 'mathjs'

// Eigene math.js-Instanz: rechnet numerisch und komplett offline im Browser.
// Symbolische Befehle (solve, factor, ...) übernimmt der SymPy-Server.
const math = create(all, { number: 'number', precision: 14 })

/**
 * Wandelt die Schreibweise des Tastenfelds (wie am CAS-Rechner) in math.js-Syntax um.
 * Wie am Rechner gilt: log = Zehnerlogarithmus, ln = natürlicher Logarithmus, ℯ = Eulersche Zahl.
 */
export function toMathSyntax(expression) {
  return expression
    .replaceAll('×', '*')
    .replaceAll('·', '*')
    .replaceAll('÷', '/')
    .replaceAll('−', '-')
    .replaceAll('π', 'pi')
    .replaceAll('ℯ', 'e')
    .replaceAll('²', '^2')
    .replaceAll('³', '^3')
    .replaceAll('√', 'sqrt')
    .replace(/\blog\(/g, 'log10(')
    .replace(/\bln\(/g, 'log(')
    .replace(/(\d+(?:\.\d+)?)°/g, '($1 deg)')
}

/** Formatiert ein math.js-Ergebnis für die Anzeige (mit echtem Minuszeichen). */
export function formatResult(value) {
  const text = math.format(value, { precision: 10, lowerExp: -6, upperExp: 12 })
  return text.replace(/(^|[^e])-/g, '$1−')
}

/** Übersetzt Fehler von math.js in kurze deutsche Meldungen mit Lösungshinweis. */
export function describeMathError(error, expression) {
  const message = String(error?.message ?? '')
  const open = (expression.match(/\(/g) ?? []).length
  const close = (expression.match(/\)/g) ?? []).length
  if (open > close || /Parenthesis \) expected/.test(message)) return 'Klammer nicht geschlossen. Es fehlt eine „)“.'
  if (close > open) return 'Eine „)“ zu viel.'
  if (/=/.test(expression)) return 'Das ist eine Gleichung. Wähle „solve“, um sie zu lösen.'
  const undefinedSymbol = message.match(/Undefined symbol (\w+)/)
  if (undefinedSymbol) {
    return `„${undefinedSymbol[1]}“ hat keinen Wert. Für Rechnungen mit Variablen einen Befehl wie „solve“ wählen.`
  }
  if (/Unexpected end of expression/.test(message)) return 'Die Eingabe endet zu früh. Prüfe den Schluss des Ausdrucks.'
  if (/Value expected|Unexpected operator/.test(message)) return 'Hier fehlt eine Zahl oder ein Rechenzeichen ist doppelt.'
  return 'Die Eingabe enthält einen Syntaxfehler.'
}

/**
 * Rechnet einen Ausdruck numerisch aus.
 * @returns {{ ok: true, result: string, value: number } | { ok: false, error: string }}
 */
export function evaluateExpression(expression) {
  if (!expression.trim()) return { ok: false, error: 'Die Eingabe ist leer.' }
  try {
    const value = math.evaluate(toMathSyntax(expression))
    if (typeof value === 'function' || value === undefined || value === null) {
      return { ok: false, error: 'Kein Ergebnis. Prüfe die Eingabe.' }
    }
    if (typeof value === 'number' && !Number.isFinite(value)) {
      return { ok: false, error: Number.isNaN(value) ? 'Das Ergebnis ist nicht definiert.' : 'Division durch null ist nicht definiert.' }
    }
    return { ok: true, result: formatResult(value), value }
  } catch (error) {
    return { ok: false, error: describeMathError(error, expression) }
  }
}
