import { reactive, ref } from 'vue'

const base = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000').replace(/\/$/, '')
let token = sessionStorage.getItem('library-token')
export const user = ref(null)
export const requestError = ref('')
export async function api(path, method = 'GET', body) {
  let response
  try {
    response = await fetch(base + path, { method, headers: {
      ...(token ? { Authorization: `Token ${token}` } : {}),
      ...(body !== undefined ? { 'Content-Type': 'application/json' } : {}),
    }, body: body === undefined ? undefined : JSON.stringify(body) })
  } catch {
    throw new Error('Не удалось подключиться к Django. Проверь запуск сервера и CORS.')
  }
  if (response.status === 204) return
  const data = await response.json().catch(() => null)
  if (!response.ok) {
    if (response.status === 401 && token) clearSession()
    throw new Error(data ? Object.entries(data).map(([key, value]) => `${key}: ${[].concat(value).join(', ')}`).join('; ') : `Ошибка сервера (${response.status}).`)
  }
  return data
}
function clearSession() {
  token = null
  sessionStorage.removeItem('library-token')
  user.value = null
  for (const key of Object.keys(db)) db[key] = []
}
export async function profile() {
  const row = await api('/auth/users/me/')
  user.value = { ...row, staff: row.is_staff === true }
}
export async function restore() {
  if (token) try { await profile() } catch (error) { clearSession(); requestError.value = error.message }
}
export async function login(username, password) {
  token = (await api('/auth/token/login/', 'POST', { username, password })).auth_token
  sessionStorage.setItem('library-token', token)
  try { await profile() } catch (error) { clearSession(); throw error }
}
export async function logout() {
  await api('/auth/token/logout/', 'POST')
  clearSession()
}
export const get = path => api(`/api/${path}`)
export const post = (resource, data) => api(`/api/${resource}/`, 'POST', data)
export const patch = (resource, id, data) => api(`/api/${resource}/${id}/`, 'PATCH', data)
export const remove = (resource, id) => api(`/api/${resource}/${id}/`, 'DELETE')
export const save = (resource, id, data) => id ? patch(resource, id, data) : post(resource, data)
export const db = reactive({ authors: [], publishers: [], sections: [], rooms: [], books: [], copies: [], readers: [], loans: [] })
export const today = () => {
  const now = new Date()
  return new Date(now - now.getTimezoneOffset() * 60000).toISOString().slice(0, 10)
}
export const now = () => new Date().toISOString()
export const label = (rows, id, key = 'name') => rows.find(row => row.id === id)?.[key] ?? '—'
export const field = (key, title, type = 'text', options = null, optional = false) => ({ key, title, type, options, optional })
export const choices = (rows, key = 'name') => rows.map(row => ({ title: row[key], value: row.id }))
export const statuses = { ACTIVE: 'В фонде', LOST: 'Утрачен', WRITTEN_OFF: 'Списан' }
export const educations = { PRIMARY: 'Начальное', SECONDARY: 'Среднее', VOCATIONAL: 'Профессиональное', HIGHER: 'Высшее', OTHER: 'Другое' }
export const directories = { authors: 'authors', publishers: 'publishers', sections: 'sections', rooms: 'reading-rooms' }
export const bookRow = r => ({ id: r.id_book, title: r.title, year: r.publication_year, publisher: r.publisher, section: r.section, authors: r.authors.map(a => a.id_author) })
export const copyRow = r => ({ id: r.id_copy, inventory: r.inventory_no, acquired: r.acquired_at, status: r.status, book: r.book })
const latest = rows => [...rows].filter(row => Date.parse(row.valid_from) <= Date.now() && (!row.valid_to || Date.parse(row.valid_to) > Date.now())).sort((a,b) => b.valid_from.localeCompare(a.valid_from))[0]
export async function loadCatalog() {
  const [authors, publishers, sections, rooms, books] = await Promise.all(['authors','publishers','sections','reading-rooms','books'].map(key => get(`${key}/`)))
  Object.assign(db, {
    authors: authors.map(r => ({ id: r.id_author, name: r.full_name })),
    publishers: publishers.map(r => ({ id: r.id_publisher, name: r.name })),
    sections: sections.map(r => ({ id: r.id_section, name: r.name })),
    rooms: rooms.map(r => ({ id: r.id_room, name: r.name, number: r.room_number, capacity: r.capacity })),
    books: books.map(bookRow),
  })
}
export async function loadStaff() {
  const [copies, locations, readers, tickets, rooms, loans] = await Promise.all(['copies','copy-rooms','readers','reader-tickets','reader-rooms','loans'].map(key => get(`${key}/`)))
  Object.assign(db, {
    copies: copies.map(r => {
      const history = locations.filter(row => row.copy === r.id_copy)
      const current = latest(history)
      return { ...copyRow(r), location: current?.id_location, room: current?.room, history: history.map(row => ({ ...row, date: row.valid_from })) }
    }),
    readers: readers.map(r => ({ id: r.id_reader, name: r.full_name, passport: r.passport_no, birth: r.birth_date, phone: r.phone, address: r.address, education: r.education, degree: r.has_degree, registered: r.registered_at, renewed: r.last_regeq_at, removed: r.deregistered_at, ticket: latest(tickets.filter(row => row.reader === r.id_reader))?.ticket_no, room: latest(rooms.filter(row => row.reader === r.id_reader))?.room })),
    loans: loans.map(r => ({ id: r.id_loan, copy: r.copy, reader: r.reader, issued: r.issued_at, due: r.due_at, returned: r.returned_at })),
  })
}
export async function refresh() {
  await loadCatalog()
  if (user.value?.staff) await loadStaff()
}
export async function run(task, error = requestError) {
  error.value = ''
  try { await task(); return true } catch (cause) { error.value = cause.message; return false }
}
export async function mutate(task, error = requestError, reload = refresh) {
  return run(async () => {
    try { await task() }
    catch (cause) { await reload().catch(() => {}); throw cause }
    await reload()
  }, error)
}
