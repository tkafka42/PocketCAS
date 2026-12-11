<template>
  <q-layout view="hHh Lpr lFf">
    <q-header class="bg-primary text-white app-header">
      <q-toolbar class="app-toolbar">
        <!-- Burger nur im Hochformat am Handy; ab 600 px ist das Menü immer sichtbar -->
        <q-btn
          v-if="isCompact"
          flat
          dense
          round
          icon="menu"
          aria-label="Menü öffnen"
          @click="drawerOpen = !drawerOpen"
        />

        <img src="/logo.svg" alt="" class="app-logo" />
        <q-toolbar-title class="app-title">
          PocketCAS
          <span v-if="currentItem" class="app-title__page">· {{ currentItem.label }}</span>
        </q-toolbar-title>

        <div v-if="!online" class="offline-chip" role="status" data-test="offline-chip">
          <q-icon name="cloud_off" size="18px" />
          <span class="offline-chip__label">Offline</span>
          <q-tooltip>Keine Verbindung. Numerisch rechnen und das Heft lesen geht weiter.</q-tooltip>
        </div>
      </q-toolbar>
    </q-header>

    <q-footer v-if="waitingWorker" class="update-footer" data-test="update-banner">
      <div class="update-banner" role="alert">
        <q-icon name="system_update" size="22px" />
        <span class="update-banner__text">Neue Version verfügbar</span>
        <q-btn unelevated no-caps color="accent" text-color="dark" label="Neu laden" @click="applyUpdate" />
      </div>
    </q-footer>

    <q-drawer
      v-model="drawerOpen"
      show-if-above
      :breakpoint="599"
      :mini="isMini"
      :width="232"
      :mini-width="76"
      bordered
      class="app-drawer"
    >
      <!-- Im Overlay-Menü deckt die Leiste die Kopfzeile ab, deshalb Logo hier wiederholen -->
      <div v-if="isCompact" class="drawer-brand">
        <img src="/logo.svg" alt="PocketCAS Logo" class="drawer-brand__logo" />
        <div>
          <div class="drawer-brand__name">PocketCAS</div>
          <div class="drawer-brand__tagline">CAS für die Hosentasche</div>
        </div>
      </div>

      <q-list padding>
        <q-item
          v-for="item in navItems"
          :key="item.name"
          :to="{ name: item.name }"
          exact
          clickable
          v-ripple
          active-class="app-nav--active"
          class="app-nav"
          @click="closeIfCompact"
        >
          <q-item-section avatar>
            <q-icon :name="item.icon" />
          </q-item-section>
          <q-item-section>
            <q-item-label>{{ item.label }}</q-item-label>
            <q-item-label caption>{{ item.caption }}</q-item-label>
          </q-item-section>
          <q-tooltip v-if="isMini" anchor="center right" self="center left">
            {{ item.label }}
          </q-tooltip>
        </q-item>
      </q-list>
    </q-drawer>

    <LoginDialog @authenticated="startSync" />

    <q-page-container>
      <router-view />
    </q-page-container>
  </q-layout>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useQuasar } from 'quasar'
import { useRoute } from 'vue-router'
import { useOnline } from '@/composables/useOnline'
import { applyUpdate, waitingWorker } from '@/utils/appUpdate'
import { api, loginRequired } from '@/api/client'
import LoginDialog from '@/components/LoginDialog.vue'
import { useCommandsStore } from '@/stores/commands'
import { useNotebookStore } from '@/stores/notebook'

const $q = useQuasar()
const route = useRoute()
const { online } = useOnline()
const notebook = useNotebookStore()
const commands = useCommandsStore()

// Heft und Befehlsliste mit dem Server abgleichen (Fehler bleiben still, das Heft ist lokal)
async function startSync() {
  await Promise.allSettled([notebook.sync(), commands.load()])
}

async function connect() {
  if (!online.value) return
  try {
    const { authenticated } = await api('/session')
    if (authenticated) await startSync()
    else loginRequired.value = true
  } catch {
    // Server nicht erreichbar: weiter mit dem lokalen Heft
  }
}

onMounted(async () => {
  await notebook.init()
  await connect()
})

// Verbindung wieder da: Warteschlange abarbeiten
watch(online, (isOnline) => {
  if (isOnline) connect()
})

const navItems = [
  { name: 'calculator', label: 'Rechner', caption: 'Tastenfeld & CAS', icon: 'calculate' },
  { name: 'scan', label: 'Scannen', caption: 'Foto oder Zeichnung', icon: 'document_scanner' },
  { name: 'notebook', label: 'Heft', caption: 'Gespeicherte Aufgaben', icon: 'menu_book' },
  { name: 'measure', label: 'Messen', caption: 'Winkel, GPS, Messreihe', icon: 'straighten' },
  { name: 'settings', label: 'Einstellungen', caption: 'Darstellung & App', icon: 'settings' },
  { name: 'imprint', label: 'Impressum', caption: 'Projekt & Lizenzen', icon: 'info' },
]

const drawerOpen = ref(false)

// < 600 px: Burger-Menü · 600–1023 px: schmale Icon-Leiste · ab 1024 px: volle Navigation
const isCompact = computed(() => $q.screen.width < 600)
const isMini = computed(() => !isCompact.value && $q.screen.width < 1024)

const currentItem = computed(() => navItems.find((item) => item.name === route.name))

function closeIfCompact() {
  if (isCompact.value) drawerOpen.value = false
}
</script>

<style lang="scss" scoped>
.app-toolbar {
  min-height: 52px;
  gap: 8px;
}

.app-logo {
  width: 30px;
  height: 30px;
  border-radius: 8px;
  box-shadow: 0 0 0 1px rgba(255, 255, 255, 0.25);
}

.app-title {
  font-weight: 600;
  font-size: 1.1rem;
  padding-left: 4px;
}

.app-title__page {
  font-weight: 400;
  opacity: 0.85;
}

.drawer-brand {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  background: $primary;
  color: #fff;
}

.drawer-brand__logo {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  box-shadow: 0 0 0 1px rgba(255, 255, 255, 0.25);
}

.drawer-brand__name {
  font-size: 1.1rem;
  font-weight: 600;
}

.drawer-brand__tagline {
  font-size: 0.8rem;
  opacity: 0.85;
}

.app-nav {
  margin: 2px 8px;
  border-radius: 10px;

  // Schmale Icon-Leiste: Quasar setzt hier width: 100 %, mit Rand ragt der Eintrag sonst über die Leiste
  .q-drawer--mini & {
    width: auto !important; // Quasar-Selektor ist spezifischer
  }
}

.app-nav--active {
  background: rgba($accent, 0.18);
  color: $primary;
  font-weight: 600;

  .body--dark & {
    color: $accent;
  }
}

.offline-chip {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 4px 12px;
  border-radius: 999px;
  background: $accent;
  color: $ink;
  font-size: 0.8rem;
  font-weight: 600;
}

.update-footer {
  background: $ink;
  color: #fff;
}

.update-banner {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px 16px;
  padding-bottom: calc(8px + env(safe-area-inset-bottom));
  max-width: 720px;
  margin: 0 auto;
}

.update-banner__text {
  flex: 1;
  min-width: 0;
  font-weight: 500;
}

// Querformat am Handy: niedrigere Kopfzeile, damit mehr Platz für den Inhalt bleibt
@media (orientation: landscape) and (max-height: 500px) {
  .app-toolbar {
    min-height: 42px;
  }
  .app-logo {
    width: 24px;
    height: 24px;
  }
}
</style>
