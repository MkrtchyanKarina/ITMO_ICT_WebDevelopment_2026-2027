<script setup>
import { onMounted, ref } from 'vue'
import { educations, get, run, today } from '../api.js'

const month = ref(today().slice(0, 7))
const report = ref(null)
const stats = ref(null)
const under20 = ref(0)
const groups = ref([])
onMounted(() => run(async () => {
  const [demographics, young, older, rare] = await Promise.all(['reader-demographics', 'readers-under-20', 'loans-older-than-month', 'rare-book-loans'].map(name => get(`reports/${name}/`)))
  stats.value = demographics
  under20.value = young.reader_count
  groups.value = [{ title: 'Невозвращённые выдачи старше месяца', rows: older }, { title: 'Текущие выдачи редких книг', rows: rare }]
}))

async function generate() {
  if (!/^\d{4}-(0[1-9]|1[0-2])$/.test(month.value)) return
  report.value = null
  await run(async () => { report.value = await get(`reports/monthly/?month=${encodeURIComponent(month.value)}`) })
}
</script>

<template>
  <v-container class="py-8">
    <h1 class="text-h4 mb-4">Отчёты</h1>
    <v-card v-if="stats" title="Статистика читателей" class="mb-4">
      <v-card-text>
        <p>Действующих читателей: {{ stats.reader_count }}</p>
        <p>Младше 20 лет: {{ under20 }}</p>
        <p>С учёной степенью: {{ stats.degree_percent }}%</p>
        <ul class="ml-5"><li v-for="(education, code) in educations" :key="code">{{ education }}: {{ stats.education_percent[code] }}%</li></ul>
      </v-card-text>
    </v-card>
    <v-card v-for="group in groups" :key="group.title" :title="group.title" class="mb-4">
      <v-card-text>
        <p v-if="!group.rows.length">Выдач нет.</p>
        <v-list v-else><v-list-item v-for="row in group.rows" :key="row.id_loan" :title="`${row.copy__book__title} — ${row.reader__full_name}`" :subtitle="`Выдан: ${row.issued_at}; вернуть до: ${row.due_at}`" /></v-list>
      </v-card-text>
    </v-card>
    <v-card title="Месячный отчёт">
      <v-card-text>
        <v-form @submit.prevent="generate">
          <v-text-field v-model="month" label="Месяц отчёта" type="month" required />
          <v-btn type="submit" color="primary">Сформировать отчёт</v-btn>
        </v-form>
        <template v-if="report">
          <p class="mt-4">{{ report.month }} · Новых читателей: {{ report.registrations.reader_count }}</p>
          <ul class="ml-5"><li v-for="room in report.registrations.rooms" :key="room.id_room">{{ room.name }}: {{ room.reader_count }}</li></ul>
          <v-table>
            <thead><tr><th>День</th><th>Экземпляры</th><th>Читатели</th><th>По залам (экземпляры / читатели)</th></tr></thead>
            <tbody><tr v-for="row in report.days" :key="row.date"><td>{{ row.date }}</td><td>{{ row.copy_count }}</td><td>{{ row.reader_count }}</td><td><div v-for="room in row.rooms" :key="room.id_room">{{ room.name }}: {{ room.copy_count }} / {{ room.reader_count }}</div></td></tr></tbody>
          </v-table>
        </template>
      </v-card-text>
    </v-card>
  </v-container>
</template>
