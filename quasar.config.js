// Configuration for your app
// https://v2.quasar.dev/quasar-cli-vite/quasar-config-file

import { defineConfig } from '#q-app'

export default defineConfig((/* ctx */) => {
  return {
    boot: [],

    // JetBrains Mono (SIL OFL 1.1) als Webfont für Formeln und Tasten
    css: ['~@fontsource-variable/jetbrains-mono/wght.css', 'app.scss'],

    extras: ['roboto-font', 'material-icons', 'material-symbols-outlined'],

    build: {
      target: {},
      vueRouterMode: 'hash',
    },

    devServer: {
      open: false,
      // In der Entwicklung leitet Vite /api an den FastAPI-Server weiter (gleiche Herkunft, Cookie geht mit)
      proxy: {
        '/api': { target: 'http://127.0.0.1:8000', changeOrigin: false },
      },
    },

    framework: {
      config: {
        brand: {},
      },
      iconSet: 'material-icons',
      lang: 'de-DE',
      plugins: ['Notify', 'Dialog', 'LocalStorage'],
    },

    animations: [],

    // https://v2.quasar.dev/quasar-cli-vite/developing-pwa/configuring-pwa
    pwa: {
      workboxMode: 'InjectManifest',
      swFilename: 'sw.js',
      manifestFilename: 'manifest.json',
      injectPWAMetaTags: true,
    },
  }
})
