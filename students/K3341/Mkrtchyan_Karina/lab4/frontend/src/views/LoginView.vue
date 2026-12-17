<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { login, run } from '../api.js'

const username = ref('')
const password = ref('')
const message = ref('')
const router = useRouter()

const pending = ref(false)
async function submitLogin() {
  if (pending.value) return
  if (!username.value.trim() || !password.value) {
    message.value = 'Введи логин и пароль.'
    return
  }

  pending.value = true
  if (await run(() => login(username.value.trim(), password.value), message)) await router.push('/profile')
  pending.value = false
}
</script>

<template>
  <v-container class="py-8">
    <v-card class="mx-auto" max-width="420" title="Вход в библиотеку">
      <v-card-text>
        <v-alert v-if="$route.query.registered === '1'" type="success" class="mb-4">Аккаунт создан. Теперь можно войти.</v-alert>
        <v-form @submit.prevent="submitLogin">
          <v-text-field
            v-model="username"
            label="Логин"
            autocomplete="username"
          />

          <v-text-field
            v-model="password"
            label="Пароль"
            type="password"
            autocomplete="current-password"
          />

          <v-alert
            v-if="message"
            class="mb-4"
            type="error"
          >
            {{ message }}
          </v-alert>

          <v-btn type="submit" color="primary" block :loading="pending">
            Войти
          </v-btn>
        </v-form>
        <v-btn to="/register" variant="text" class="mt-2" block>
  Зарегистрироваться
</v-btn>
      </v-card-text>
    </v-card>
  </v-container>
</template>
