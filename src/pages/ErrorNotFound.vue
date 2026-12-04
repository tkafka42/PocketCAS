<template>
  <div class="not-found karo-paper">
    <div class="not-found__card paper-card">
      <div class="math not-found__code">404 ≠ Seite</div>
      <p>Diese Seite gibt es nicht.</p>
      <q-btn color="primary" unelevated no-caps icon="calculate" label="Zum Rechner" to="/" />
    </div>
  </div>
</template>

<style lang="scss" scoped>
.not-found {
  min-height: 100dvh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 16px;
}

.not-found__card {
  padding: 32px;
  text-align: center;
}

.not-found__code {
  font-size: 2.2rem;
  color: $primary;
  margin-bottom: 8px;
}
</style>
