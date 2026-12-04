<template>
  <q-page class="page-padding">
    <div class="page-head">
      <div>
        <h1 class="page-title">Einstellungen</h1>
        <p class="page-subtitle">Darstellung und App-Verhalten</p>
      </div>
    </div>

    <div class="settings-grid">
      <section class="paper-card settings-card">
        <h2 class="section-title">Darstellung</h2>
        <q-btn-toggle
          :model-value="settings.darkMode"
          :options="darkModeOptions"
          spread
          no-caps
          unelevated
          toggle-color="primary"
          color="white"
          text-color="primary"
          class="settings-toggle"
          @update:model-value="settings.setDarkMode"
        />
      </section>

      <section class="paper-card settings-card">
        <h2 class="section-title">Rückmeldung</h2>
        <q-toggle
          :model-value="settings.vibration"
          label="Vibration bei Ergebnis oder Fehler"
          color="primary"
          @update:model-value="settings.setVibration"
        />
      </section>

      <section class="paper-card settings-card">
        <h2 class="section-title">Heft</h2>
        <p>{{ notebook.count }} Aufgaben gespeichert.</p>
        <q-btn outline color="negative" icon="restart_alt" label="Testdaten wiederherstellen" no-caps @click="confirmReset" />
      </section>

      <section class="paper-card settings-card about">
        <img src="/logo.svg" alt="PocketCAS Logo" class="about__logo" />
        <div>
          <h2 class="section-title">PocketCAS</h2>
          <p class="q-mb-none">Ein Computer-Algebra-System für die Hosentasche.</p>
          <p class="text-caption text-secondary-ink">Version {{ version }} · Talha Yigit</p>
        </div>
      </section>
    </div>
  </q-page>
</template>

<script setup>
import { useQuasar } from 'quasar'
import { useNotebookStore } from '@/stores/notebook'
import { useSettingsStore } from '@/stores/settings'

const $q = useQuasar()
const notebook = useNotebookStore()
const settings = useSettingsStore()
const version = import.meta.env.PACKAGE_VERSION ?? '0.1.0'

const darkModeOptions = [
  { value: 'auto', label: 'System', icon: 'brightness_auto' },
  { value: false, label: 'Hell', icon: 'light_mode' },
  { value: true, label: 'Dunkel', icon: 'dark_mode' },
]

function confirmReset() {
  $q.dialog({
    title: 'Heft zurücksetzen?',
    message: 'Alle eigenen Aufgaben werden gelöscht und durch Testdaten ersetzt.',
    cancel: { label: 'Abbrechen', flat: true, noCaps: true },
    ok: { label: 'Zurücksetzen', color: 'negative', unelevated: true, noCaps: true },
  }).onOk(() => {
    notebook.resetToSamples()
    $q.notify({ message: 'Testdaten wiederhergestellt', icon: 'restart_alt' })
  })
}
</script>

<style lang="scss" scoped>
.settings-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 12px;
  max-width: 960px;
}

.settings-card {
  padding: 16px;
}

.settings-toggle {
  border: 1px solid $grid-line;
  border-radius: 10px;
  overflow: hidden;
}

.about {
  display: flex;
  align-items: center;
  gap: 16px;
}

.about__logo {
  width: 64px;
  height: 64px;
  border-radius: 14px;
}
</style>
