import { defineStore } from 'pinia'
import { Dark, LocalStorage } from 'quasar'

const STORAGE_KEY = 'pocketcas.settings.v1'

const defaults = {
  darkMode: 'auto', // 'auto' | true | false
  vibration: true,
}

export const useSettingsStore = defineStore('settings', {
  state: () => ({ ...defaults, ...(LocalStorage.getItem(STORAGE_KEY) ?? {}) }),

  actions: {
    apply() {
      Dark.set(this.darkMode)
    },

    setDarkMode(value) {
      this.darkMode = value
      this.apply()
      this.persist()
    },

    setVibration(value) {
      this.vibration = value
      this.persist()
    },

    persist() {
      LocalStorage.set(STORAGE_KEY, { darkMode: this.darkMode, vibration: this.vibration })
    },
  },
})
