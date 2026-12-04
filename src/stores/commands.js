import { defineStore } from 'pinia'
import { LocalStorage } from 'quasar'
import { api } from '@/api/client'

const CACHE_KEY = 'pocketcas.commands.v1'

/** Schnellwahl im Rechner (Reihenfolge = Anzeige). null = nur rechnen. */
export const QUICK_COMMANDS = [null, 'solve', 'factor', 'expand']

/** Deutsche Kurzbeschreibungen der wichtigsten Befehle. Alle anderen zeigen ihre Syntax. */
export const GERMAN_SUMMARIES = {
  solve: 'Gleichung, Ungleichung oder System lösen',
  cSolve: 'Gleichung komplex lösen',
  nSolve: 'Gleichung numerisch lösen',
  zeros: 'Nullstellen als Liste',
  cZeros: 'komplexe Nullstellen',
  factor: 'Faktorisieren',
  cFactor: 'komplex faktorisieren',
  expand: 'Ausmultiplizieren',
  propFrac: 'Echter Bruch / Partialbruch',
  comDenom: 'Auf gemeinsamen Nenner bringen',
  getNum: 'Zähler',
  getDenom: 'Nenner',
  d: 'Ableitung',
  '∫': 'Integral (unbestimmt oder bestimmt)',
  limit: 'Grenzwert',
  taylor: 'Taylorpolynom',
  tangentLine: 'Tangente',
  normalLine: 'Normale',
  fMin: 'Minimumstelle',
  fMax: 'Maximumstelle',
  arcLen: 'Bogenlänge',
  deSolve: 'Differentialgleichung lösen',
  'Σ': 'Summe einer Folge',
  'Π': 'Produkt einer Folge',
  polyRoots: 'Nullstellen eines Polynoms',
  polyEval: 'Polynom auswerten',
  polyDegree: 'Grad eines Polynoms',
  polyCoeffs: 'Koeffizienten eines Polynoms',
  gcd: 'größter gemeinsamer Teiler',
  lcm: 'kleinstes gemeinsames Vielfaches',
  nCr: 'Kombinationen (Binomialkoeffizient)',
  nPr: 'Variationen',
  mod: 'Rest der Division',
  approx: 'als Dezimalzahl',
  exact: 'exakt (als Bruch)',
  abs: 'Betrag',
  round: 'Runden',
  det: 'Determinante',
  'rref': 'Gauß-Jordan (reduzierte Stufenform)',
  linSolve: 'Lineares Gleichungssystem lösen',
  mean: 'Mittelwert',
  median: 'Median',
  stDevSamp: 'Standardabweichung (Stichprobe)',
  normCdf: 'Normalverteilung: Wahrscheinlichkeit',
  invNorm: 'Normalverteilung: Quantil',
  binomPdf: 'Binomialverteilung: P(X = k)',
  binomCdf: 'Binomialverteilung: P(a ≤ X ≤ b)',
}

/** Zerlegt „solve(Equation,Var[=Guess]) | …“ in die Pflicht-Parameter. */
function requiredParams(signature) {
  const match = signature.match(/^[^(]*\(([^)]*)\)/)
  if (!match) return []
  return match[1].split('[')[0].split(',').map((p) => p.trim()).filter(Boolean)
}

export const useCommandsStore = defineStore('commands', {
  state: () => ({
    list: LocalStorage.getItem(CACHE_KEY) ?? [],
    loading: false,
  }),

  getters: {
    byName: (state) => {
      const map = new Map()
      for (const command of state.list) {
        map.set(command.name.toLowerCase(), command)
        for (const alias of command.aliases) map.set(alias.toLowerCase(), command)
      }
      return map
    },
    categories: (state) => [...new Set(state.list.map((c) => c.category))].sort((a, b) => a.localeCompare(b, 'de')),
  },

  actions: {
    async load() {
      this.loading = true
      try {
        this.list = await api('/commands')
        LocalStorage.set(CACHE_KEY, this.list)
      } finally {
        this.loading = false
      }
    },

    find(name) {
      return name ? this.byName.get(name.toLowerCase()) ?? null : null
    },

    summary(command) {
      return GERMAN_SUMMARIES[command.name] ?? null
    },

    /** Braucht der Befehl als zweites Argument eine Variable (solve, d, ∫, zeros …)? */
    needsVariable(name) {
      const command = this.find(name)
      if (!command) return false
      const params = requiredParams(command.signature)
      return params.length >= 2 && /^Var/.test(params[1])
    },
  },
})
