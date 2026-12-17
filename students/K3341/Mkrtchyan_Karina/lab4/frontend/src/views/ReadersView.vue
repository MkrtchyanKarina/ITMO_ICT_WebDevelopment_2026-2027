<script setup>
import { computed, ref } from 'vue'
import RecordEditor from '../components/RecordEditor.vue'
import { db, post, patch, save as saveRecord, mutate, choices, field, label, educations, today } from '../api.js'

const editing = ref(null)
const error = ref('')
const message = ref('')
const fields = computed(() => [field('name', 'ФИО'), field('passport', 'Номер паспорта'), field('birth', 'Дата рождения', 'date'), field('address', 'Адрес'), field('phone', 'Телефон', 'tel', null, true), field('education', 'Образование', 'select', Object.entries(educations).map(([value, title]) => ({ value, title }))), field('degree', 'Есть учёная степень', 'checkbox'), field('ticket', 'Номер билета'), field('room', 'Зал', 'select', choices(db.rooms)), field('registered', 'Дата регистрации', 'date'), field('renewed', 'Дата перерегистрации', 'date', null, true)])
const current = reader => db.loans.filter(loan => loan.reader === reader.id && !loan.returned)
async function save(record) {
  if (db.readers.some(row => row.id !== record.id && (row.ticket === record.ticket || row.passport === record.passport))) {
    error.value = 'Номер билета или паспорта уже используется.'
    return
  }
  record.renewed ||= record.registered
  if (record.birth > today() || record.registered < record.birth || record.renewed < record.registered || record.renewed > today()) {
    error.value = 'Проверь даты рождения, регистрации и перерегистрации.'
    return
  }
  if (await mutate(async () => {
    const old = db.readers.find(row => row.id === record.id)
    const reader = await saveRecord('readers', record.id, { full_name: record.name, passport_no: record.passport, birth_date: record.birth, address: record.address, phone: record.phone || null, education: record.education, has_degree: !!record.degree, registered_at: record.registered, last_regeq_at: record.renewed })
    const date = old ? today() : record.registered
    if (old?.ticket !== record.ticket) await post('reader-tickets', { reader: reader.id_reader, ticket_no: record.ticket, valid_from: date })
    if (old?.room !== record.room) await post('reader-rooms', { reader: reader.id_reader, room: record.room, valid_from: date })
  }, error)) editing.value = null
}
async function removeExpired() {
  if (!window.confirm('Снять с учёта читателей, у которых истёк срок регистрации?')) return
  let result
  if (await mutate(async () => { result = await post('readers/deregister-expired') })) message.value = `Снято с учёта: ${result.deregistered_count}.`
}
async function removeReader(row) {
  if (window.confirm(`Снять с учёта: ${row.name}?`)) await mutate(() => patch('readers', row.id, { deregistered_at: today() }))
}
</script>

<template>
  <v-container class="py-8">
    <h1 class="text-h4 mb-4">Читатели</h1>
    <div class="d-flex flex-wrap ga-2 mb-4">
      <v-btn color="primary" @click="error = ''; editing = { registered: today(), degree: false }">Записать читателя</v-btn>
      <v-btn variant="tonal" @click="removeExpired">Снять с учёта по истечении срока</v-btn>
    </div>
    <v-alert v-if="message" type="info" class="mb-4">{{ message }}</v-alert>
    <p v-if="!db.readers.length">Читателей пока нет.</p>
    <v-expansion-panels>
      <v-expansion-panel v-for="row in db.readers" :key="row.id" :title="row.name">
        <v-expansion-panel-text>
          <p>Билет: {{ row.ticket }} · {{ label(db.rooms, row.room) }}</p>
          <p>Регистрация: {{ row.registered }} · Перерегистрация: {{ row.renewed }}</p>
          <p>{{ row.removed ? `Снят с учёта: ${row.removed}` : 'На учёте' }}</p>
          <h2 class="text-h6 mt-3">Текущие выдачи</h2>
          <p v-if="!current(row).length">Нет невозвращённых экземпляров.</p>
          <v-list v-else><v-list-item v-for="loan in current(row)" :key="loan.id" :title="label(db.copies, loan.copy, 'inventory')" :subtitle="`Вернуть до ${loan.due}`" /></v-list>
          <div class="d-flex flex-wrap ga-2 mt-3">
            <v-btn variant="tonal" @click="error = ''; editing = row">Редактировать</v-btn>
            <v-btn v-if="!row.removed" variant="tonal" @click="error = ''; editing = { ...row, renewed: today() }">Перерегистрировать</v-btn>
            <v-btn v-if="!row.removed" variant="text" color="error" @click="removeReader(row)">Снять с учёта</v-btn>
          </div>
        </v-expansion-panel-text>
      </v-expansion-panel>
    </v-expansion-panels>
    <RecordEditor :open="!!editing" title="Читатель" :record="editing" :fields="fields" :error="error" @save="save" @close="editing = null" />
  </v-container>
</template>
