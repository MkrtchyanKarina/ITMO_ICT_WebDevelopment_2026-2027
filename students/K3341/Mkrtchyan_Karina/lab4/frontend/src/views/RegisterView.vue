<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { api, run } from '../api.js'
const router = useRouter()
const pending = ref(false)

const username = ref('')
const email = ref('')
const password = ref('')
const passwordConfirmation = ref('')
const message = ref('')

async function submitRegistration() {
  if (pending.value) return

  if (!username.value.trim() || !password.value || !passwordConfirmation.value) {
    message.value = 'Заполни логин, пароль и подтверждение пароля.'
    return
  }

  if (password.value !== passwordConfirmation.value) {
    message.value = 'Пароли не совпадают.'
    return
  }

  pending.value = true
  if (await run(() => api('/auth/users/', 'POST', { username: username.value.trim(), email: email.value.trim(), password: password.value }), message)) await router.push('/login?registered=1')
  pending.value = false
}
</script>

<template>
  <v-container class="py-8">
    <v-card class="mx-auto" max-width="420" title="Регистрация">
      <v-card-text>
        <v-form @submit.prevent="submitRegistration">
          <v-text-field
            v-model="username"
            label="Логин"
            autocomplete="username"
          />
          <v-text-field
            v-model="email"
            label="Email (необязательно)"
            type="email"
            autocomplete="email"
          />
          <v-text-field
            v-model="password"
            label="Пароль"
            type="password"
            autocomplete="new-password"
          />
          <v-text-field
            v-model="passwordConfirmation"
            label="Повтори пароль"
            type="password"
            autocomplete="new-password"
          />

          <v-alert v-if="message" class="mb-4" type="error">
            {{ message }}
          </v-alert>

          <v-btn type="submit" color="primary" block :loading="pending">
            Зарегистрироваться
          </v-btn>
        </v-form>

        <v-btn to="/login" variant="text" class="mt-2" block>
          Уже есть аккаунт? Войти
        </v-btn>
      </v-card-text>
    </v-card>
  </v-container>
</template>
