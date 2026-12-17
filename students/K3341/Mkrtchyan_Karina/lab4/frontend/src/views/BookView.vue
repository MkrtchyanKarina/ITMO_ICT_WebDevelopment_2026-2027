<script setup>
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { db, user, choices, label, statuses, today, get, post, patch, run, bookRow, copyRow } from '../api.js'

const route = useRoute()
const book = ref(null)
const copies = ref([])
const rooms = ref([])
const ciphers = ref([])
const authors = ref([])
const loading = ref(false)
const code = ref('')
const date = ref(today())
async function load(id) {
  const [detail, counts, history] = await Promise.all([get(`books/${id}/`), get(`books/${id}/copies-by-room/`), user.value?.staff ? get('book-ciphers/') : []])
  if (String(id) !== route.params.id) return
  book.value = bookRow(detail)
  authors.value = book.value.authors
  copies.value = detail.copies.map(copyRow)
  rooms.value = counts
  ciphers.value = history.filter(row => row.book === Number(id))
}
watch(() => route.params.id, async id => {
  if (!id) return
  loading.value = true
  book.value = null
  await run(() => load(id))
  if (id === route.params.id) loading.value = false
}, { immediate: true })
async function saveAuthors() {
  const id = book.value.id
  await run(async () => { await patch('books', id, { author_ids: authors.value }); await load(id) })
}
async function saveCipher() {
  if (!code.value.trim() || !date.value) return
  const id = book.value.id
  if (await run(async () => { await post('book-ciphers', { book: id, cipher: code.value.trim(), valid_from: date.value }); await load(id) })) code.value = ''
}
</script>

<template>
  <v-container class="py-8">
    <v-btn to="/books" variant="text" class="mb-3">К каталогу</v-btn>
    <v-progress-linear v-if="loading" indeterminate />
    <v-alert v-else-if="!book" type="warning">Книга не загружена.</v-alert>
    <template v-else>
      <h1 class="text-h4 mb-4">{{ book.title }}</h1>
      <p>Авторы: {{ book.authors.map(id => label(db.authors, id)).join(', ') || '—' }}</p>
      <p>Издательство: {{ label(db.publishers, book.publisher) }}, {{ book.year }}</p>
      <p class="mb-4">Раздел: {{ label(db.sections, book.section) }}</p>
      <h2 class="text-h6">Экземпляры</h2>
      <v-list v-if="copies.length"><v-list-item v-for="copy in copies" :key="copy.id" :title="copy.inventory" :subtitle="statuses[copy.status]" /></v-list>
      <p v-else>Экземпляров нет.</p>
      <h2 class="text-h6 mt-4">Количество по залам</h2>
      <v-list><v-list-item v-for="room in rooms" :key="room.id_room" :title="room.name" :subtitle="`В фонде: ${room.copy_count}`" /></v-list>
      <v-card v-if="user?.staff" title="Управление изданием" class="mt-4">
        <v-card-text>
          <v-select v-model="authors" :items="choices(db.authors)" label="Авторы" multiple />
          <v-btn class="mb-4" @click="saveAuthors">Сохранить авторов</v-btn>
          <h2 class="text-h6">История шифров</h2>
          <p v-if="!ciphers.length">Записей пока нет.</p>
          <v-list><v-list-item v-for="row in ciphers" :key="row.id_cipher_hist" :title="row.cipher" :subtitle="`${row.valid_from} — ${row.valid_to ?? 'по настоящее время'}`" /></v-list>
          <v-form @submit.prevent="saveCipher">
            <v-text-field v-model="code" label="Новый шифр" required />
            <v-text-field v-model="date" label="Дата начала действия" type="date" required />
            <v-btn type="submit" color="primary">Добавить шифр</v-btn>
          </v-form>
        </v-card-text>
      </v-card>
    </template>
  </v-container>
</template>
