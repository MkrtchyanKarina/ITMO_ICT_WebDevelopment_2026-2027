<script setup>
import { computed, ref } from 'vue'
import RecordEditor from '../components/RecordEditor.vue'
import { db, user, save as saveRecord, remove as deleteRecord, mutate, choices, field, label } from '../api.js'

const query = ref('')
const editing = ref(null)
const removing = ref(null)
const error = ref('')
const fields = computed(() => [field('title', 'Название'), field('year', 'Год', 'number'),
  field('publisher', 'Издательство', 'select', choices(db.publishers)), field('section', 'Раздел', 'select', choices(db.sections)),
  field('authors', 'Авторы', 'multiple', choices(db.authors), true)])
const authors = book => book.authors.map(id => label(db.authors, id)).join(', ')
const filtered = computed(() => db.books.filter(book => `${book.title} ${authors(book)}`.toLowerCase().includes(query.value.trim().toLowerCase())))
async function save(record) {
  if (!Number.isInteger(record.year) || record.year < 1400 || record.year > 2100) {
    error.value = 'Укажи целый год от 1400 до 2100.'
    return
  }
  if (await mutate(() => saveRecord('books', record.id, { title: record.title, publication_year: record.year, publisher: record.publisher, section: record.section, author_ids: record.authors ?? [] }), error)) editing.value = null
}
async function remove() {
  if (await mutate(() => deleteRecord('books', removing.value.id), error)) removing.value = null
}
</script>

<template>
  <v-container class="py-8">
    <h1 class="text-h4 mb-4">Каталог книг</h1>
    <v-text-field v-model="query" label="Поиск по названию или автору" />
    <v-btn v-if="user?.staff" color="primary" class="mb-4" @click="error = ''; editing = { authors: [], ciphers: [] }">Добавить книгу</v-btn>
    <v-table>
      <thead><tr><th>Название</th><th>Авторы</th><th>Год</th><th v-if="user?.staff">Действия</th></tr></thead>
      <tbody>
        <tr v-for="book in filtered" :key="book.id">
          <td><RouterLink :to="`/books/${book.id}`">{{ book.title }}</RouterLink></td><td>{{ authors(book) || '—' }}</td><td>{{ book.year }}</td>
          <td v-if="user?.staff">
            <v-btn variant="text" @click="error = ''; editing = book">Изменить</v-btn>
            <v-btn variant="text" color="error" @click="error = ''; removing = book">Удалить</v-btn>
          </td>
        </tr>
      </tbody>
    </v-table>
    <p v-if="!filtered.length" class="mt-4">Книги не найдены.</p>
    <RecordEditor :open="!!editing" title="Издание" :record="editing" :fields="fields" :error="error" @save="save" @close="editing = null" />
    <v-dialog :model-value="!!removing" max-width="480" @update:model-value="!$event && (removing = null)">
      <v-card :title="`Удалить «${removing?.title}»?`">
        <v-card-text v-if="error"><v-alert type="error">{{ error }}</v-alert></v-card-text>
        <v-card-actions><v-btn @click="removing = null">Отмена</v-btn><v-btn color="error" @click="remove">Удалить</v-btn></v-card-actions>
      </v-card>
    </v-dialog>
  </v-container>
</template>
