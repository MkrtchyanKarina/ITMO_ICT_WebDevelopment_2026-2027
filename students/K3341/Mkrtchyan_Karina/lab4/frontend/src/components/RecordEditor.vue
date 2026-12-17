<script setup>
import { ref, watch } from 'vue'

const props = defineProps({ open: Boolean, title: String, fields: Array, record: Object, error: String })
const emit = defineEmits(['close', 'save'])
const draft = ref({})
const form = ref()
watch(() => props.open, (open) => {
  if (open) draft.value = { ...props.record }
}, { immediate: true })

function rules(field) {
  return field.optional ? [] : [value => (
    Array.isArray(value) ? value.length > 0 : value != null && String(value).trim() !== ''
  ) || 'Заполни поле.']
}

async function submit() {
  if (!(await form.value.validate()).valid) return
  const record = { ...draft.value }
  for (const field of props.fields) {
    if (field.type === 'number') record[field.key] = Number(record[field.key])
    if (typeof record[field.key] === 'string') record[field.key] = record[field.key].trim()
  }
  emit('save', record)
}
</script>

<template>
  <v-dialog :model-value="open" max-width="560" @update:model-value="!$event && emit('close')">
    <v-card :title="title">
      <v-card-text>
        <v-form ref="form" @submit.prevent="submit">
          <v-alert v-if="error" type="error" class="mb-4">{{ error }}</v-alert>
          <template v-for="item in fields" :key="item.key">
            <v-select v-if="item.options" v-model="draft[item.key]" :label="item.title"
              :items="item.options" :multiple="item.type === 'multiple'" :rules="rules(item)" />
            <v-checkbox v-else-if="item.type === 'checkbox'" v-model="draft[item.key]" :label="item.title" />
            <v-text-field v-else v-model="draft[item.key]" :label="item.title" :type="item.type" :rules="rules(item)" />
          </template>
          <v-btn type="submit" color="primary" class="mr-2">Сохранить</v-btn>
          <v-btn variant="text" @click="emit('close')">Отмена</v-btn>
        </v-form>
      </v-card-text>
    </v-card>
  </v-dialog>
</template>
