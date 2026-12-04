<template>
  <q-page class="page-padding">
    <div class="page-head">
      <div>
        <h1 class="page-title">Messen</h1>
        <p class="page-subtitle">Mit den Sensoren des Handys Werte erfassen und damit rechnen</p>
      </div>
    </div>

    <div class="mode-grid">
      <article v-for="mode in modes" :key="mode.key" class="paper-card mode-card">
        <div class="mode-card__icon">
          <q-icon :name="mode.icon" size="28px" />
        </div>
        <div class="mode-card__text">
          <h2 class="section-title">{{ mode.title }}</h2>
          <p class="mode-card__sensor">Sensor: {{ mode.sensor }}</p>
          <p>{{ mode.description }}</p>
        </div>
        <div class="mode-card__action">
          <q-btn color="primary" :label="mode.action" no-caps unelevated disable />
          <q-badge color="accent" text-color="dark" :label="mode.milestone" />
          <q-tooltip>Wird in der finalen Abgabe umgesetzt</q-tooltip>
        </div>
      </article>
    </div>
  </q-page>
</template>

<script setup>
const modes = [
  {
    key: 'angle',
    icon: 'architecture',
    title: 'Winkelmesser',
    sensor: 'Lagesensor',
    description:
      'Handy an eine Kante legen oder über die Kante zur Baumspitze peilen. Der Winkel wird als Variable übernommen, z. B. für die Höhe mit dem Tangens.',
    action: 'Winkel messen',
    milestone: 'Abgabe 4',
  },
  {
    key: 'gps',
    icon: 'location_on',
    title: 'Geo-Flächen',
    sensor: 'GPS',
    description:
      'Eckpunkte im Gelände ablaufen, z. B. einen Sportplatz. Die App berechnet Strecke und Fläche und zeigt das Vieleck auf einer Karte.',
    action: 'Punkte setzen',
    milestone: 'Abgabe 4',
  },
  {
    key: 'motion',
    icon: 'vibration',
    title: 'Messreihe',
    sensor: 'Bewegungssensor',
    description:
      'Eine Bewegung aufzeichnen, z. B. das Handy als Pendel, und per Regression eine passende Funktion bestimmen.',
    action: 'Aufzeichnen',
    milestone: 'Abgabe 4',
  },
]
</script>

<style lang="scss" scoped>
.mode-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 12px;
}

.mode-card {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 16px;
}

.mode-card__icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba($accent, 0.18);
  color: $primary;

  .body--dark & {
    color: $accent;
  }
}

.mode-card__text {
  flex: 1;

  p {
    margin: 0 0 6px;
  }
}

.mode-card__sensor {
  font-size: 0.8rem;
  color: $secondary;
}

.mode-card__action {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
</style>
