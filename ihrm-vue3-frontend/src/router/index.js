import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue')
  },
  {
    path: '/',
    component: () => import('../views/Layout.vue'),
    children: [
      {
        path: '',
        redirect: '/employees'
      },
      {
        path: '/employees',
        name: 'Employees',
        component: () => import('../views/Employees.vue')
      },
      {
        path: '/departments',
        name: 'Departments',
        component: () => import('../views/Departments.vue')
      },
      {
        path: '/performance',
        name: 'Performance',
        component: () => import('../views/Performance.vue')
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  
  if (to.path !== '/login' && !authStore.token) {
    next('/login')
  } else if (to.path === '/login' && authStore.token) {
    next('/')
  } else {
    next()
  }
})

export default router
