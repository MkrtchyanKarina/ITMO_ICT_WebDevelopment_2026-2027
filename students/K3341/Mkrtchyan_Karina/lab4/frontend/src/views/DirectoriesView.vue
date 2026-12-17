<script setup>
import { computed, ref } from 'vue'
import { db, user, directories, save as saveRecord, remove as deleteRecord, mutate, field } from '../api.js'
import RecordEditor from '../components/RecordEditor.vue'

const types = { authors: 'Авторы', publishers: 'Издательства', sections: 'Разделы', rooms: 'Читальные залы' }
const tab = ref('authors')
const editing = ref(null)
const error = ref('')
const message = ref('')
const fields = computed(() => [field('name', tab.value === 'authors' ? 'ФИО' : 'Название'),
  ...(tab.value === 'rooms' ? [field('number', 'Номер зала'), field('capacity', 'Вместимость', 'number')] : [])])
async function save(record) {
  if (tab.value === 'rooms' && (!Number.isInteger(record.capacity) || record.capacity < 1)) {
    error.value = 'Вместимость должна быть положительным целым числом.'
    return
  }
  const data = tab.value === 'authors' ? { full_name: record.name } : { name: record.name }
  if (tab.value === 'rooms') Object.assign(data, { room_number: record.number, capacity: record.capacity })
  if (await mutate(() => saveRecord(directories[tab.value], record.id, data), error)) editing.value = null
}
async function remove(row) {
  if (window.confirm(`Удалить «${row.name}»?`)) await mutate(() => deleteRecord(directories[tab.value], row.id), message)
}
</script>

<template>
  <v-container class="py-8">
    <h1 class="text-h4 mb-4">Справочники</h1>
    <v-select v-model="tab" :items="Object.entries(types).map(([value, title]) => ({ value, title }))" label="Справочник" @update:model-value="message = ''" />
    <v-btn v-if="user?.staff" color="primary" class="mb-4" @click="error = ''; editing = {}">Добавить запись</v-btn>
    <v-alert v-if="message" type="warning" class="mb-4">{{ message }}</v-alert>
    <v-list v-if="db[tab].length">
      <v-list-item v-for="row in db[tab]" :key="row.id" :title="row.name" :subtitle="tab === 'rooms' ? `№ ${row.number}, мест: ${row.capacity}` : undefined">
        <template v-if="user?.staff" #append>
          <v-btn variant="text" @click="error = ''; editing = row">Изменить</v-btn>
          <v-btn variant="text" color="error" @click="remove(row)">Удалить</v-btn>
        </template>
      </v-list-item>
    </v-list>
    <p v-else>Записей пока нет.</p>
    <RecordEditor :open="!!editing" :title="types[tab]" :fields="fields" :record="editing" :error="error" @save="save" @close="editing = null" />
  </v-container>
</template>
