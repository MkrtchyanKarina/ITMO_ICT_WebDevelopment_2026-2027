import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import { createVuetify } from 'vuetify'
import * as components from 'vuetify/components'
import * as directives from 'vuetify/directives'
import 'vuetify/styles'

import App from './App.vue'
import LoginView from './views/LoginView.vue'
import RegisterView from './views/RegisterView.vue'
import ProfileView from './views/ProfileView.vue'
import CatalogView from './views/CatalogView.vue'
import BookView from './views/BookView.vue'
import DirectoriesView from './views/DirectoriesView.vue'
import CopiesView from './views/CopiesView.vue'
import ReadersView from './views/ReadersView.vue'
import LoansView from './views/LoansView.vue'
import ReportsView from './views/ReportsView.vue'
import { user, restore, run, refresh, requestError } from './api.js'

const vuetify = createVuetify({ components, directives })

const router = createRouter({
  history: createWebHistory(),
  routes: [
      { path: '/', redirect: '/login' },
      { path: '/login', component: LoginView },
      { path: '/register', component: RegisterView },
      { path: '/profile', component: ProfileView, meta: { auth: true } },
      { path: '/books', component: CatalogView, meta: { auth: true } },
      { path: '/books/:id', component: BookView, meta: { auth: true } },
      { path: '/directories', component: DirectoriesView, meta: { auth: true } },
      { path: '/copies', component: CopiesView, meta: { staff: true } },
      { path: '/readers', component: ReadersView, meta: { staff: true } },
      { path: '/loans', component: LoansView, meta: { staff: true } },
      { path: '/reports', component: ReportsView, meta: { staff: true } },
      { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

const restoring = restore()
router.beforeEach(async to => {
  await restoring
  if ((to.meta.auth || to.meta.staff) && !user.value) return '/login'
  if (to.meta.staff && !user.value.staff) return '/books'
  if (user.value && ['/login', '/register'].includes(to.path)) return '/profile'
  if (to.meta.auth || to.meta.staff) {
    await run(refresh)
    if (!user.value) return '/login'
  } else if (to.path !== '/login') requestError.value = ''
})

createApp(App).use(vuetify).use(router).mount('#app')
