<template>
  <router-view />
</template>

<script setup>
import { useSettingsStore } from '@/stores/settings'

// Gespeicherte Einstellungen (z. B. Dark Mode) beim Start anwenden
useSettingsStore().apply()
</script>
