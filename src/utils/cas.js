import { api } from '@/api/client'
import { useCommandsStore } from '@/stores/commands'
import { evaluateExpression } from '@/utils/calculator'

/** Dezimalform nur, wenn sie mehr zeigt als das exakte Ergebnis (nicht bloß „2.“ statt „2“). */
export function usefulDecimal(decimal, text) {
  if (!decimal) return null
  const plain = (value) => value.replace(/(\d)\.(?!\d)/g, '$1').replace(/[−-]/g, '-').replace(/\s/g, '')
  return plain(decimal) === plain(text) ? null : decimal
}

/** Teilt an Kommas, die nicht in Klammern stehen. */
export function splitTopLevel(text) {
  const parts = []
  let depth = 0
  let current = ''
  for (const char of text) {
    if ('([{'.includes(char)) depth += 1
    if (')]}'.includes(char)) depth -= 1
    if (char === ',' && depth === 0) {
      parts.push(current)
      current = ''
    } else {
      current += char
    }
  }
  parts.push(current)
  return parts.map((part) => part.trim())
}

const PREFERRED = ['x', 'y', 'z', 't']

/**
 * Errät die Variable(n) eines Ausdrucks.
 * Gleichungssystem (… and …): alle Einzelbuchstaben als Liste, z. B. {x,y}.
 * Sonst: x, wenn vorhanden, oder der einzige Einzelbuchstabe.
 */
export function guessVariable(expression) {
  const letters = new Set(
    [...expression.matchAll(/(?<![A-Za-zÀ-ÿ_.])([a-zA-Z])(?![A-Za-zÀ-ÿ_(])/g)].map((m) => m[1]),
  )
  if (/\band\b/.test(expression) && letters.size > 1) {
    const sorted = [...letters].sort((a, b) => {
      const ia = PREFERRED.indexOf(a)
      const ib = PREFERRED.indexOf(b)
      return (ia < 0 ? 99 : ia) - (ib < 0 ? 99 : ib) || a.localeCompare(b)
    })
    return `{${sorted.join(',')}}`
  }
  if (letters.has('x')) return 'x'
  return letters.size === 1 ? [...letters][0] : null
}

/** Ergänzt bei solve, d, ∫ … die Variable, wenn sie fehlt: „x^2=4“ → „x^2=4, x“. */
export function withDefaultVariable(expression, command) {
  if (!command || !useCommandsStore().needsVariable(command)) return expression
  if (splitTopLevel(expression).length > 1) return expression
  const variable = guessVariable(expression)
  return variable ? `${expression}, ${variable}` : expression
}

/**
 * Rechnet eine Aufgabe. Online mit dem CAS-Server (exakt + Dezimal), offline numerisch.
 * @returns {Promise<{ ok: true, status: 'solved'|'no_solution', expression: string,
 *   resultText: string, resultLatex: string|null, resultDecimal: string|null, offline: boolean }
 *   | { ok: false, code: string, message: string }>}
 */
export async function calculate({ expression, command = null, online = true }) {
  const input = withDefaultVariable(expression.trim(), command)
  if (!input) return { ok: false, code: 'SYNTAX_ERROR', message: 'Die Eingabe ist leer.' }

  if (online) {
    try {
      const result = await api('/evaluate', { method: 'POST', body: { expression: input, command } })
      if (result.status === 'no_solution') {
        return {
          ok: true,
          status: 'no_solution',
          expression: input,
          resultText: 'keine Lösung',
          resultLatex: '\\text{keine Lösung}',
          resultDecimal: null,
          offline: false,
        }
      }
      return {
        ok: true,
        status: result.status,
        expression: input,
        resultText: result.text,
        resultLatex: result.latex,
        resultDecimal: usefulDecimal(result.decimal, result.text),
        offline: false,
      }
    } catch (error) {
      // Nur bei fehlender Verbindung auf math.js ausweichen, Rechenfehler direkt melden
      if (!error.isNetwork || command) return { ok: false, code: error.code, message: error.message }
    }
  }

  if (command) {
    return { ok: false, code: 'OFFLINE', message: `„${command}“ braucht den Server. Offline geht nur numerisches Rechnen.` }
  }
  const outcome = evaluateExpression(input)
  if (!outcome.ok) return { ok: false, code: 'SYNTAX_ERROR', message: outcome.error }
  return {
    ok: true,
    status: 'solved',
    expression: input,
    resultText: outcome.result,
    resultLatex: null,
    resultDecimal: null,
    offline: true,
  }
}
