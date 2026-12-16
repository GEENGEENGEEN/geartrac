import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import LoginView from '@/views/LoginView.vue'
import SignupView from '@/views/SignupView.vue'
import GearsView from '@/views/GearsView.vue'
import SlipsView from '@/views/SlipsView.vue'
import LogsView from '@/views/LogsView.vue'
import DashboardView from '@/views/DashboardView.vue'
import { checkAuth, isAuthenticated, isGuest, waitForAuthInit } from '../auth.js'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView,
    },
    {
      path: '/login',
      name: 'login',
      component: LoginView,
    },
    {
      path: '/signup',
      name: 'signup',
      component: SignupView,
    },
    {
      path: '/gears',
      name: 'gears',
      component: GearsView,
      meta: { requiresAuth: true },
    },
    {
      path: '/slips',
      name: 'slips',
      component: SlipsView,
      meta: { requiresAuth: true },
    },
    {
      path: '/logs',
      name: 'logs',
      component: LogsView,
      meta: { requiresAuth: true },
    },
    {
      path: '/dashboard',
      name: 'dashboard',
      component: DashboardView,
      meta: { requiresAuth: true, requiresNonGuest: true },
    }
  ],
})

router.beforeEach(async (to, from, next) => {
  if (to.meta.requiresAuth) {
    // Wait for auth initialization to complete
    await waitForAuthInit()

    // Check if user is authenticated
    if (!isAuthenticated.value) {
      next({ name: 'login' })
      return
    }

    // Check if route requires non-guest user
    if (to.meta.requiresNonGuest && isGuest.value) {
      next({ name: 'home' })
      return
    }
  }
  next()
})

export default router
