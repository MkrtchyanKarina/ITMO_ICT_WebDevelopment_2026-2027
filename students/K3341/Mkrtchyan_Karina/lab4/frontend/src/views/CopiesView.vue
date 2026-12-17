<script setup>
import { computed, ref } from 'vue'
import RecordEditor from '../components/RecordEditor.vue'
import { db, post, patch, mutate, choices, field, label, statuses, today, now } from '../api.js'

const editing = ref(null)
const error = ref('')
const fields = computed(() => editing.value?.id ? [field('room', 'Зал', 'select', choices(db.rooms)), field('status', 'Статус', 'select', Object.entries(statuses).map(([value, title]) => ({ value, title })))] : [
  field('book', 'Книга', 'select', choices(db.books, 'title')), field('inventory', 'Инвентарный номер'), field('acquired', 'Дата приёма', 'date'), field('room', 'Зал', 'select', choices(db.rooms)),
])
async function save(record) {
  if (!record.id && db.copies.some(copy => copy.inventory === record.inventory)) {
    error.value = 'Такой инвентарный номер уже существует.'
    return
  }
  if (await mutate(async () => {
  if (record.id) {
    const copy = db.copies.find(row => row.id === record.id)
    const time = now()
    if (copy.status !== record.status) await patch('copies', record.id, { status: record.status })
    if (record.status === 'ACTIVE' && copy.room !== record.room) await post('copy-rooms', { copy: record.id, room: record.room, valid_from: time })
    else if (record.status !== 'ACTIVE' && copy.location) await patch('copy-rooms', copy.location, { valid_to: time })
  } else {
    const copy = await post('copies', { book: record.book, inventory_no: record.inventory, acquired_at: record.acquired })
    await post('copy-rooms', { copy: copy.id_copy, room: record.room, valid_from: now() })
  }
  }, error)) editing.value = null
}
</script>

<template>
  <v-container class="py-8">
    <h1 class="text-h4 mb-4">Учёт экземпляров</h1>
    <v-btn color="primary" class="mb-4" @click="error = ''; editing = { acquired: today() }">Принять в фонд</v-btn>
    <p v-if="!db.copies.length">Экземпляров пока нет.</p>
    <v-expansion-panels>
      <v-expansion-panel v-for="copy in db.copies" :key="copy.id" :title="`${copy.inventory} — ${label(db.books, copy.book, 'title')}`">
        <v-expansion-panel-text>
          <p>Принят: {{ copy.acquired }} · {{ statuses[copy.status] }} · {{ label(db.rooms, copy.room) }}</p>
          <h2 class="text-h6 mt-3">История размещения</h2>
          <v-list><v-list-item v-for="row in copy.history" :key="row.id_location" :title="label(db.rooms, row.room)" :subtitle="`${row.date} — ${row.valid_to ?? 'по настоящее время'}`" /></v-list>
          <v-btn variant="tonal" @click="error = ''; editing = copy">Изменить зал или статус</v-btn>
        </v-expansion-panel-text>
      </v-expansion-panel>
    </v-expansion-panels>
    <RecordEditor :open="!!editing" title="Экземпляр" :record="editing" :fields="fields" :error="error" @save="save" @close="editing = null" />
  </v-container>
</template>
