import { createRouter, createWebHistory } from 'vue-router'
import LoginView from '../views/LoginView.vue'
import RegisterView from '../views/RegisterView.vue'
import AdminDashboard from '../views/AdminDashboard.vue'
import CompanyDashboard from '../views/CompanyDashboard.vue'
import StudentDashboard from '../views/StudentDashboard.vue'
import ManageCompanies from '../views/ManageCompanies.vue'
import StudentRegisterView from '../views/StudentRegisterView.vue'
import CompanyRegisterView from '../views/CompanyRegisterView.vue'
import ManageStudents from '../views/ManageStudents.vue'
import ManageDrives from '../views/ManageDrives.vue'
import ManageApplications from '../views/ManageApplications.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      redirect: '/login'
    },
    {
      path: '/login',
      name: 'login',
      component: LoginView
    },
    {
      path: '/register',
      redirect: '/register/student'
    },
    {
      path: '/register/student',
      name: 'register_student',
      component: StudentRegisterView
    },
    {
      path: '/register/company',
      name: 'register_company',
      component: CompanyRegisterView
    },
    {
      path: '/admin',
      redirect: '/admin/dashboard'
    },
    {
      path: '/admin/dashboard',
      name: 'admin_dashboard',
      component: AdminDashboard,
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/admin/companies',
      name: 'admin_companies',
      component: ManageCompanies,
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/admin/students',
      name: 'admin_students',
      component: ManageStudents,
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/admin/drives',
      name: 'admin_drives',
      component: ManageDrives,
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/admin/applications',
      name: 'admin_applications',
      component: ManageApplications,
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/company',
      name: 'company',
      component: CompanyDashboard,
      meta: { requiresAuth: true, role: 'company' }
    },
    {
      path: '/student',
      name: 'student',
      component: StudentDashboard,
      meta: { requiresAuth: true, role: 'student' }
    }
  ]
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token');
  const role = localStorage.getItem('role');
  
  if (to.meta.requiresAuth && !token) {
    next({ name: 'login' })
  } else if (to.meta.requiresAuth && to.meta.role !== role) {
    next({ name: 'login' })
  } else {
    next()
  }
})

export default router
