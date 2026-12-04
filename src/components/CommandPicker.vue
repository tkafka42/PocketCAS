<template>
  <q-dialog v-model="open" :maximized="$q.screen.lt.sm" @show="focusSearch">
    <q-card class="picker" data-test="command-picker">
      <header class="picker__head">
        <h2 class="section-title picker__title">Befehl wählen</h2>
        <q-btn flat round dense icon="close" aria-label="Schließen" v-close-popup />
      </header>

      <div class="picker__search">
        <q-input
          ref="searchRef"
          v-model="query"
          outlined
          dense
          clearable
          placeholder="Suchen, z. B. solve, Ableitung, Matrix"
          aria-label="Befehl suchen"
          input-class="math"
        >
          <template #prepend><q-icon name="search" /></template>
        </q-input>
        <div class="picker__chips" role="group" aria-label="Kategorie">
          <q-chip
            v-for="category in ['Alle', ...commands.categories]"
            :key="category"
            clickable
            dense
            :outline="activeCategory !== category"
            :color="activeCategory === category ? 'primary' : undefined"
            :text-color="activeCategory === category ? 'white' : undefined"
            @click="activeCategory = category"
          >
            {{ category }}
          </q-chip>
        </div>
      </div>

      <div v-if="!commands.list.length" class="picker__empty">
        <q-spinner v-if="commands.loading" color="primary" size="32px" />
        <p v-else>Die Befehlsliste lädt, sobald der Server erreichbar ist.</p>
      </div>
      <p v-else-if="!filtered.length" class="picker__empty">Kein Befehl passt zu „{{ query }}“.</p>

      <q-virtual-scroll v-else :items="filtered" class="picker__list" separator v-slot="{ item }">
        <q-item
          :key="item.name"
          clickable
          :disable="!online && !item.offline"
          :data-command="item.name"
          @click="choose(item)"
        >
          <q-item-section>
            <q-item-label class="picker__name math">{{ item.name }}</q-item-label>
            <q-item-label caption class="picker__signature math">{{ item.signature }}</q-item-label>
            <q-item-label v-if="commands.summary(item)" caption>{{ commands.summary(item) }}</q-item-label>
          </q-item-section>
          <q-item-section side>
            <q-badge v-if="item.offline" outline color="secondary" label="offline" />
          </q-item-section>
          <q-tooltip v-if="!online && !item.offline">{{ OFFLINE_REASON }}</q-tooltip>
        </q-item>
      </q-virtual-scroll>
    </q-card>
  </q-dialog>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useQuasar } from 'quasar'
import { OFFLINE_REASON, useOnline } from '@/composables/useOnline'
import { GERMAN_SUMMARIES, useCommandsStore } from '@/stores/commands'

const open = defineModel({ type: Boolean, default: false })
const emit = defineEmits(['select'])

const $q = useQuasar()
const commands = useCommandsStore()
const { online } = useOnline()

const query = ref('')
const activeCategory = ref('Alle')
const searchRef = ref(null)

function normalize(text) {
  return (text ?? '').toLowerCase().normalize('NFKD').replace(/\p{Diacritic}/gu, '')
}

const filtered = computed(() => {
  const needle = normalize(query.value?.trim())
  const inCategory = commands.list.filter(
    (c) => activeCategory.value === 'Alle' || c.category === activeCategory.value,
  )
  if (!needle) return inCategory
  const scored = []
  for (const command of inCategory) {
    const name = normalize(command.name)
    const aliases = command.aliases.map(normalize)
    let score = -1
    if (name === needle || aliases.includes(needle)) score = 0
    else if (name.startsWith(needle) || aliases.some((a) => a.startsWith(needle))) score = 1
    else if (name.includes(needle)) score = 2
    else if (normalize(GERMAN_SUMMARIES[command.name]).includes(needle)) score = 3
    else if (normalize(command.summary).includes(needle) || normalize(command.signature).includes(needle)) score = 4
    if (score >= 0) scored.push([score, command])
  }
  return scored.sort((a, b) => a[0] - b[0]).map(([, command]) => command)
})

function focusSearch() {
  if ($q.screen.gt.xs) searchRef.value?.focus()
}

function choose(command) {
  emit('select', command.name)
  open.value = false
  query.value = ''
}
</script>

<style lang="scss" scoped>
.picker {
  width: min(560px, 92vw);
  max-height: min(720px, 88dvh);
  display: flex;
  flex-direction: column;
}

.picker__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 12px 0 16px;
}

.picker__title {
  margin: 0;
}

.picker__search {
  padding: 8px 16px 8px;
  border-bottom: 1px solid $grid-line;

  .body--dark & {
    border-color: #2c3b4e;
  }
}

.picker__chips {
  display: flex;
  gap: 4px;
  overflow-x: auto;
  padding-top: 8px;
  scrollbar-width: none;

  .q-chip {
    flex-shrink: 0;
    margin: 0;
  }
}

.picker__list {
  flex: 1;
  min-height: 0;
}

.picker__name {
  font-weight: 600;
  color: $primary;

  .body--dark & {
    color: $accent;
  }
}

.picker__signature {
  overflow-wrap: anywhere;
}

.picker__empty {
  padding: 32px 16px;
  text-align: center;
  color: $secondary;
}

// Maximiert am Handy: volle Höhe nutzen
.q-dialog__inner--maximized .picker {
  width: 100%;
  max-height: none;
  height: 100%;
}
</style>
