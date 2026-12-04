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
        <p class="q-mb-sm">{{ notebook.count }} Aufgaben im Heft.</p>
        <p class="sync-status" data-test="sync-status">
          <q-icon :name="notebook.pendingCount ? 'cloud_upload' : 'cloud_done'" size="20px" />
          {{ syncLabel }}
        </p>
        <p v-if="notebook.lastError" class="sync-error">{{ notebook.lastError }}</p>
        <div class="settings-actions">
          <span>
            <q-btn
              outline
              color="primary"
              icon="sync"
              label="Jetzt synchronisieren"
              no-caps
              :loading="notebook.syncing"
              :disable="!online"
              @click="syncNow"
            />
            <q-tooltip v-if="!online">{{ OFFLINE_REASON }}</q-tooltip>
          </span>
          <span>
            <q-btn outline color="primary" icon="logout" label="Abmelden" no-caps :disable="!online" @click="logout" />
            <q-tooltip v-if="!online">{{ OFFLINE_REASON }}</q-tooltip>
          </span>
        </div>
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
import { computed } from 'vue'
import { useQuasar } from 'quasar'
import { api, loginRequired } from '@/api/client'
import { OFFLINE_REASON, useOnline } from '@/composables/useOnline'
import { useNotebookStore } from '@/stores/notebook'
import { useSettingsStore } from '@/stores/settings'

const $q = useQuasar()
const notebook = useNotebookStore()
const settings = useSettingsStore()
const { online } = useOnline()
const version = import.meta.env.PACKAGE_VERSION ?? '0.1.0'

const darkModeOptions = [
  { value: 'auto', label: 'System', icon: 'brightness_auto' },
  { value: false, label: 'Hell', icon: 'light_mode' },
  { value: true, label: 'Dunkel', icon: 'dark_mode' },
]

const syncLabel = computed(() => {
  const pending = notebook.pendingCount
  if (!pending) return 'Alles mit dem Server abgeglichen.'
  return `${pending} ${pending === 1 ? 'Änderung wartet' : 'Änderungen warten'} auf den Server.`
})

async function syncNow() {
  await notebook.sync()
  if (notebook.lastError) {
    $q.notify({ message: notebook.lastError, color: 'negative', icon: 'sync_problem' })
  } else {
    $q.notify({ message: 'Heft synchronisiert', color: 'positive', icon: 'cloud_done' })
  }
}

async function logout() {
  await api('/logout', { method: 'POST' }).catch(() => {})
  loginRequired.value = true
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

.sync-status {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
  color: $secondary;

  .body--dark & {
    color: #9fb4cc;
  }
}

.sync-error {
  color: $negative;

  .body--dark & {
    color: #ff8a80;
  }
}

.settings-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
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
