<script setup>
import { user, requestError } from './api.js'

const links = [
  ['/profile', 'Профиль'], ['/books', 'Каталог'], ['/directories', 'Справочники'],
  ['/copies', 'Экземпляры', true], ['/readers', 'Читатели', true],
  ['/loans', 'Выдачи', true], ['/reports', 'Отчёты', true],
]
</script>

<template>
  <v-app>
    <v-main>
      <v-container v-if="user" class="pb-0">
        <nav class="d-flex flex-wrap ga-2" aria-label="Разделы библиотеки">
          <template v-for="[path, title, staff] in links" :key="path">
            <v-btn v-if="!staff || user.staff" :to="path" variant="text">{{ title }}</v-btn>
          </template>
        </nav>
      </v-container>
      <v-container v-if="requestError" class="pb-0"><v-alert type="error" closable @click:close="requestError = ''">{{ requestError }}</v-alert></v-container>
      <RouterView />
    </v-main>
  </v-app>
</template>
