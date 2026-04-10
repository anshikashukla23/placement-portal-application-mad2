<template>
  <div id="app">
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark mb-4" style="background-color: #212529 !important;">
      <div class="container-fluid px-4">
        <router-link class="navbar-brand d-flex align-items-center text-white" to="/">
          <span style="font-size: 1.2rem; margin-right: 8px;">📄</span> Placement Portal
        </router-link>
        
        <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
          <span class="navbar-toggler-icon"></span>
        </button>
        
        <div class="collapse navbar-collapse justify-content-end" id="navbarNav">
          <ul class="navbar-nav fs-6" v-if="!isLoggedIn">
            <li class="nav-item">
              <router-link class="nav-link text-white ms-3 fw-medium" to="/login">Login</router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link text-white ms-3 fw-medium" to="/register/student">Register as Student</router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link text-white ms-3 fw-medium" to="/register/company">Register as Company</router-link>
            </li>
          </ul>
          
          <ul class="navbar-nav fs-6 align-items-center" v-if="isLoggedIn && role === 'admin'">
            <li class="nav-item">
              <router-link class="nav-link text-white-50 ms-3" to="/admin/dashboard" exact-active-class="text-white fw-bold">Dashboard</router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link text-white-50 ms-3" to="/admin/companies" active-class="text-white fw-bold">Companies</router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link text-white-50 ms-3" to="/admin/students" active-class="text-white fw-bold">Students</router-link>
            </li>
            <li class="nav-item">
              <router-link class="nav-link text-white-50 ms-3" to="/admin/drives" active-class="text-white fw-bold">Drives</router-link>
            </li>
            <li class="nav-item ms-4">
               <span class="text-warning d-flex align-items-center" style="font-size: 0.9rem;">👤 admin (admin)</span>
            </li>
            <li class="nav-item">
              <a class="nav-link text-white ms-3" style="cursor: pointer;" @click="logout">Logout</a>
            </li>
          </ul>
        </div>
      </div>
    </nav>
    <div class="container pb-5">
      <router-view></router-view>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'

const router = useRouter()
const route = useRoute()
const isLoggedIn = ref(false)
const role = ref('')

watch(() => route.path, () => {
  const token = localStorage.getItem('token')
  isLoggedIn.value = !!token
  role.value = localStorage.getItem('role') || ''
})

const logout = () => {
  localStorage.removeItem('token')
  localStorage.removeItem('role')
  router.push('/login')
}
</script>
