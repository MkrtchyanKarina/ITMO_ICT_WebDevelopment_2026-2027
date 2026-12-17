<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { user, api, profile, logout as endSession, run } from '../api.js'

const router = useRouter()
const email = ref(user.value.email)
const current = ref('')
const next = ref('')
const repeat = ref('')
const emailSaved = ref(false)
const emailError = ref('')
const pending = ref(false)
const message = ref('')
const success = ref(false)

async function saveEmail() {
  if (pending.value) return
  pending.value = true
  emailSaved.value = await run(async () => {
    await api('/auth/users/me/', 'PATCH', { email: email.value.trim() })
    await profile()
  }, emailError)
  pending.value = false
}

async function savePassword() {
  if (pending.value) return
  success.value = false
  if (next.value.length < 8) message.value = 'Новый пароль должен содержать не менее 8 символов.'
  else if (next.value !== repeat.value) message.value = 'Новые пароли не совпадают.'
  else {
    pending.value = true
    success.value = await run(() => api('/auth/users/set_password/', 'POST', { current_password: current.value, new_password: next.value }), message)
    pending.value = false
    if (success.value) {
      message.value = 'Пароль изменён.'
      current.value = next.value = repeat.value = ''
    }
  }
}

async function logout() {
  if (await run(endSession)) router.replace('/login')
}
</script>

<template>
  <v-container v-if="user" class="py-8" max-width="600">
    <h1 class="text-h4 mb-2">Личный кабинет</h1>
    <p class="mb-4">{{ user.username }} · {{ user.staff ? 'Сотрудник' : 'Пользователь' }}</p>
    <v-card title="Изменить email" class="mb-4">
      <v-card-text>
        <v-form @submit.prevent="saveEmail">
          <v-text-field v-model="email" label="Email" type="email" autocomplete="email" @update:model-value="emailSaved = false" />
          <v-alert v-if="emailError" type="error" class="mb-3">{{ emailError }}</v-alert>
          <v-alert v-if="emailSaved" type="success" class="mb-3">Email сохранён.</v-alert>
          <v-btn type="submit" color="primary" :disabled="pending">Сохранить email</v-btn>
        </v-form>
      </v-card-text>
    </v-card>
    <v-card title="Изменить пароль" class="mb-4">
      <v-card-text>
        <v-form @submit.prevent="savePassword">
          <v-text-field v-model="current" label="Текущий пароль" type="password" autocomplete="current-password" required />
          <v-text-field v-model="next" label="Новый пароль" type="password" autocomplete="new-password" required />
          <v-text-field v-model="repeat" label="Повтори новый пароль" type="password" autocomplete="new-password" required />
          <v-alert v-if="message" :type="success ? 'success' : 'error'" class="mb-3">{{ message }}</v-alert>
          <v-btn type="submit" color="primary" :disabled="pending">Сменить пароль</v-btn>
        </v-form>
      </v-card-text>
    </v-card>
    <v-btn variant="tonal" @click="logout">Выйти</v-btn>
  </v-container>
</template>
