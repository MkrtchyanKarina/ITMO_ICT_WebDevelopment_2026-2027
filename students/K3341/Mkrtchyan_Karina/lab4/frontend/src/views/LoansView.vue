<script setup>
import { computed, ref } from 'vue'
import RecordEditor from '../components/RecordEditor.vue'
import { db, post, patch, mutate, choices, field, label, today, now } from '../api.js'

const editing = ref(null)
const error = ref('')
const available = computed(() => db.copies.filter(copy => copy.status === 'ACTIVE' && !db.loans.some(loan => loan.copy === copy.id && !loan.returned)))
const fields = computed(() => [field('copy', 'Экземпляр', 'select', choices(available.value, 'inventory')), field('reader', 'Читатель', 'select', choices(db.readers.filter(row => !row.removed))), field('issued', 'Дата выдачи', 'date'), field('due', 'Срок возврата', 'date')])
async function save(record) {
  if (record.issued > today() || record.due < record.issued) {
    error.value = 'Дата выдачи не может быть в будущем, а срок возврата — раньше выдачи.'
    return
  }
  if (!available.value.some(copy => copy.id === record.copy)) {
    error.value = 'Экземпляр недоступен на указанную дату.'
    return
  }
  if (await mutate(() => post('loans', { copy: record.copy, reader: record.reader, issued_at: record.issued === today() ? now() : new Date(`${record.issued}T00:00:00`).toISOString(), due_at: new Date(`${record.due}T23:59:59`).toISOString() }), error)) editing.value = null
}
const returnCopy = row => mutate(() => patch('loans', row.id, { returned_at: now() }))
</script>

<template>
  <v-container class="py-8">
    <h1 class="text-h4 mb-4">Выдачи и возвраты</h1>
    <v-btn color="primary" class="mb-4" :disabled="!available.length || !db.readers.some(row => !row.removed)" @click="error = ''; editing = { issued: today() }">Оформить выдачу</v-btn>
    <p v-if="!available.length" class="mb-4">Нет свободных экземпляров в фонде.</p>
    <v-table>
      <thead><tr><th>Экземпляр</th><th>Читатель</th><th>Выдан</th><th>Вернуть до</th><th>Возврат</th></tr></thead>
      <tbody>
        <tr v-for="row in db.loans" :key="row.id">
          <td>{{ label(db.copies, row.copy, 'inventory') }}</td><td>{{ label(db.readers, row.reader) }}</td><td>{{ row.issued }}</td><td>{{ row.due }}</td>
          <td><span v-if="row.returned">{{ row.returned }}</span><v-btn v-else variant="text" @click="returnCopy(row)">Принять возврат</v-btn></td>
        </tr>
      </tbody>
    </v-table>
    <p v-if="!db.loans.length" class="mt-4">Выдач пока нет.</p>
    <RecordEditor :open="!!editing" title="Новая выдача" :record="editing" :fields="fields" :error="error" @save="save" @close="editing = null" />
  </v-container>
</template>
