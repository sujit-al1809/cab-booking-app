import { createRouter, createWebHistory } from 'vue-router'
import Home from './pages/Home.vue'
import Login from './pages/Login.vue'
import Register from './pages/Register.vue'
import RiderDashboard from './pages/RiderDashboard.vue'
import SurgeChecker from './pages/SurgeChecker.vue'
import DriverDashboard from './pages/DriverDashboard.vue'
import AdminDashboard from './pages/AdminDashboard.vue'
import NotFound from './pages/NotFound.vue'

const routes = [
  { path: '/', name: 'home', component: Home },
  { path: '/login', name: 'login', component: Login },
  { path: '/register', name: 'register', component: Register },
  { path: '/rider', name: 'rider', component: RiderDashboard, meta: { requiresAuth: true } },
  { path: '/surge', name: 'surge', component: SurgeChecker, meta: { requiresAuth: true } },
  { path: '/driver', name: 'driver', component: DriverDashboard, meta: { requiresAuth: true } },
  { path: '/admin', name: 'admin', component: AdminDashboard, meta: { requiresAuth: true } },
  { path: '/:pathMatch(.*)*', name: 'not-found', component: NotFound },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to) => {
  const token = localStorage.getItem('cab_token')
  const user = JSON.parse(localStorage.getItem('cab_user') || 'null')

  if (to.meta.requiresAuth && !token) {
    return { name: 'login' }
  }

  if (to.name === 'driver' && user?.role !== 'Driver' && user?.role !== 'Admin') {
    return { name: 'home' }
  }

  if (to.name === 'admin' && user?.role !== 'Admin') {
    return { name: 'home' }
  }
})

export default router
