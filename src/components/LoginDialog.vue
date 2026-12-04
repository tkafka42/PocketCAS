<template>
  <q-dialog :model-value="loginRequired" persistent data-test="login-dialog">
    <q-card class="login">
      <q-form @submit.prevent="submit">
        <q-card-section class="login__head">
          <img src="/logo.svg" alt="" class="login__logo" />
          <div>
            <h2 class="section-title login__title">Anmelden</h2>
            <p class="login__hint">Für Rechnen mit dem Server und das Heft in der Cloud.</p>
          </div>
        </q-card-section>
        <q-card-section class="login__body">
          <q-input
            v-model="password"
            type="password"
            outlined
            autofocus
            label="Passwort"
            autocomplete="current-password"
            :error="!!error"
            :error-message="error"
            data-test="login-password"
          />
        </q-card-section>
        <q-card-actions align="right" class="login__actions">
          <q-btn flat no-caps label="Später" @click="loginRequired = false" />
          <q-btn
            type="submit"
            unelevated
            no-caps
            color="accent"
            text-color="dark"
            label="Anmelden"
            :loading="busy"
            :disable="!password"
          />
        </q-card-actions>
      </q-form>
    </q-card>
  </q-dialog>
</template>

<script setup>
import { ref } from 'vue'
import { api, loginRequired } from '@/api/client'

const emit = defineEmits(['authenticated'])

const password = ref('')
const error = ref('')
const busy = ref(false)

async function submit() {
  busy.value = true
  error.value = ''
  try {
    await api('/login', { method: 'POST', body: { password: password.value } })
    loginRequired.value = false
    password.value = ''
    emit('authenticated')
  } catch (e) {
    error.value = e.message
  } finally {
    busy.value = false
  }
}
</script>

<style lang="scss" scoped>
.login {
  width: min(400px, 92vw);
}

.login__head {
  display: flex;
  align-items: center;
  gap: 12px;
  padding-bottom: 0;
}

.login__logo {
  width: 48px;
  height: 48px;
  border-radius: 12px;
}

.login__title {
  margin: 0;
}

.login__hint {
  margin: 0;
  font-size: 0.8rem;
  color: $secondary;

  .body--dark & {
    color: #9fb4cc;
  }
}

.login__actions {
  padding: 0 16px 16px;
  gap: 8px;
}
</style>
