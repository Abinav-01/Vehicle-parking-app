import { createApp } from 'vue'
import App from './App.vue'
import 'bootstrap/dist/css/bootstrap.min.css'
import { createRouter, createWebHistory } from 'vue-router'
import UserLogin from './components/UserLogin.vue'
import UserRegister from './components/UserRegister.vue'
import AdminDashboard from './components/AdminDashboard.vue'
import AdminLogin from './components/AdminLogin.vue'
import UserDashboard from './components/UserDashboard.vue'

const routes = [
  { path: '/', redirect: '/loginuser' },
  { path: '/loginuser', component: UserLogin },
  { path: '/register', component: UserRegister },
  { path: '/admin/dashboard', component: AdminDashboard },
  { path: '/loginadmin', component: AdminLogin },
  { path: '/user/dashboard', component: UserDashboard }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

const app = createApp(App)
app.use(router)
app.mount('#app')
