<template>
  <q-page class="page-padding">
    <div class="page-head">
      <div>
        <h1 class="page-title">Impressum</h1>
        <p class="page-subtitle">Angaben zum Projekt und zu den Lizenzen</p>
      </div>
    </div>

    <div class="imprint-grid">
      <section class="paper-card imprint-card imprint-owner">
        <img src="/logo.svg" alt="PocketCAS Logo" class="imprint-owner__logo" />
        <div>
          <h2 class="section-title">PocketCAS</h2>
          <p class="q-mb-none">Ein Computer-Algebra-System für die Hosentasche.</p>
          <p class="imprint-muted q-mb-none">Version {{ version }}</p>
        </div>
      </section>

      <section class="paper-card imprint-card">
        <h2 class="section-title">Verantwortlich</h2>
        <dl class="imprint-list">
          <dt>Name</dt>
          <dd data-test="imprint-owner">{{ OWNER }}</dd>
          <dt>Rahmen</dt>
          <dd>Schulprojekt im Fach „Eigene PWA“, HTL</dd>
          <dt>Quellcode</dt>
          <dd>github.com/tkafka42/PocketCAS</dd>
        </dl>
        <p class="imprint-muted q-mb-none">
          Nicht-kommerzielles Schulprojekt, Angaben nach § 25 Mediengesetz.
        </p>
      </section>

      <section class="paper-card imprint-card">
        <h2 class="section-title">Daten</h2>
        <p class="q-mb-sm">
          Das Heft liegt auf deinem Gerät (IndexedDB) und auf dem eigenen PocketCAS-Server.
          Fotos und Zeichnungen werden nur für die Erkennung hochgeladen.
        </p>
        <p class="q-mb-none">Es gibt kein Tracking, keine Werbung und keine Weitergabe an Dritte.</p>
      </section>

      <section class="paper-card imprint-card">
        <h2 class="section-title">Schriften und Lizenzen</h2>
        <ul class="imprint-licenses">
          <li v-for="item in licenses" :key="item.name">
            <span class="imprint-licenses__name" :style="item.style">{{ item.name }}</span>
            <span class="imprint-muted">{{ item.use }} · {{ item.license }}</span>
          </li>
        </ul>
      </section>
    </div>
  </q-page>
</template>

<script setup>
import { onMounted } from 'vue'

const OWNER = 'Talha Yigit'
const version = import.meta.env.PACKAGE_VERSION ?? '0.1.0'

const licenses = [
  { name: 'Roboto', use: 'Oberfläche', license: 'SIL OFL 1.1' },
  {
    name: 'JetBrains Mono',
    use: 'Formeln und Tasten',
    license: 'SIL OFL 1.1',
    style: { fontFamily: 'var(--font-math)' },
  },
  { name: 'KaTeX-Schriften', use: 'Ergebnisse', license: 'MIT' },
  { name: 'Material Icons / Symbols', use: 'Symbole', license: 'Apache 2.0' },
]

onMounted(() => {
  // Für die Abgabe: Name des Autors in der Browser-Konsole
  console.log(
    `%cPocketCAS%c erstellt von ${OWNER}`,
    'background:#1E3A5F;color:#fff;padding:2px 8px;border-radius:4px;font-weight:600',
    'color:#1E3A5F;font-weight:600;padding-left:4px',
  )
})
</script>

<style lang="scss" scoped>
.imprint-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 12px;
  max-width: 960px;
}

.imprint-card {
  padding: 16px;
}

.imprint-owner {
  display: flex;
  align-items: center;
  gap: 16px;
}

.imprint-owner__logo {
  width: 64px;
  height: 64px;
  border-radius: 14px;
  flex: none;
}

.imprint-muted {
  color: $secondary;
  font-size: 0.875rem;

  .body--dark & {
    color: #9fb4cc;
  }
}

.imprint-list {
  display: grid;
  grid-template-columns: auto 1fr;
  gap: 4px 16px;
  margin: 0 0 8px;

  dt {
    color: $secondary;

    .body--dark & {
      color: #9fb4cc;
    }
  }

  dd {
    margin: 0;
    font-weight: 500;
  }
}

.imprint-licenses {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 8px;

  li {
    display: flex;
    flex-direction: column;
  }
}

.imprint-licenses__name {
  font-weight: 600;
}
</style>
