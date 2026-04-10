<template>
  <div class="row justify-content-center">
    <div class="col-md-8 col-lg-6 mt-5">
      <div class="card shadow-sm border-0 rounded-3">
        <div class="card-body p-4 p-md-5">
          <h3 class="text-center mb-4 font-weight-bold text-primary">Create an Account</h3>
          
          <ul class="nav nav-pills nav-fill mb-4 bg-light rounded-pill p-1">
            <li class="nav-item">
              <button class="nav-link rounded-pill fw-bold" :class="{active: role === 'student'}" @click="role = 'student'">Student</button>
            </li>
            <li class="nav-item">
              <button class="nav-link rounded-pill fw-bold" :class="{active: role === 'company'}" @click="role = 'company'">Company</button>
            </li>
          </ul>

          <form @submit.prevent="handleRegister">
            <div class="mb-3">
              <label class="form-label text-muted">Username</label>
              <input type="text" class="form-control form-control-lg bg-light" v-model="form.username" required>
            </div>
            <div class="mb-3">
              <label class="form-label text-muted">Email</label>
              <input type="email" class="form-control form-control-lg bg-light" v-model="form.email" required>
            </div>
            <div class="mb-4">
              <label class="form-label text-muted">Password</label>
              <input type="password" class="form-control form-control-lg bg-light" v-model="form.password" required>
            </div>

            <div v-if="role === 'student'">
              <div class="mb-3">
                <label class="form-label text-muted">Roll Number</label>
                <input type="text" class="form-control form-control-lg bg-light" v-model="form.roll_number" required>
              </div>
              <div class="mb-3">
                <label class="form-label text-muted">Branch / Degree</label>
                <input type="text" class="form-control form-control-lg bg-light" v-model="form.branch" required placeholder="e.g. B.Tech Computer Science">
              </div>
              <div class="mb-4">
                <label class="form-label text-muted">CGPA</label>
                <input type="number" step="0.01" class="form-control form-control-lg bg-light" v-model="form.cgpa" required>
              </div>
            </div>

            <div v-if="role === 'company'">
              <div class="mb-3">
                <label class="form-label text-muted">Company Name</label>
                <input type="text" class="form-control form-control-lg bg-light" v-model="form.name" required>
              </div>
              <div class="mb-3">
                <label class="form-label text-muted">Description</label>
                <textarea class="form-control form-control-lg bg-light" v-model="form.description" rows="2" placeholder="Brief about your company"></textarea>
              </div>
              <div class="mb-4">
                <label class="form-label text-muted">Website</label>
                <input type="url" class="form-control form-control-lg bg-light" v-model="form.website" placeholder="https://...">
              </div>
            </div>

            <button type="submit" class="btn btn-primary btn-lg w-100 shadow-sm" :disabled="loading">
              <span v-if="loading" class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
              Sign Up
            </button>
            
            <div v-if="error" class="alert alert-danger mt-3 custom-alert" role="alert">
              {{ error }}
            </div>
            <div v-if="success" class="alert alert-success mt-3 custom-alert" role="alert">
              {{ success }}
              <router-link to="/login" class="alert-link"> Login Now</router-link>
            </div>
            
            <div class="text-center mt-4">
              <span class="text-muted">Already have an account? </span>
              <router-link to="/login" class="text-decoration-none fw-bold">Sign in</router-link>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import axios from 'axios'

const role = ref('student')
const loading = ref(false)
const error = ref('')
const success = ref('')

const form = ref({
  username: '',
  email: '',
  password: '',
  roll_number: '',
  branch: '',
  cgpa: '',
  name: '',
  description: '',
  website: ''
})

const handleRegister = async () => {
  loading.value = true
  error.value = ''
  success.value = ''
  
  const endpoint = role.value === 'student' ? '/api/auth/register/student' : '/api/auth/register/company'
  
  try {
    const res = await axios.post(`http://127.0.0.1:5000${endpoint}`, form.value)
    success.value = res.data.message
    Object.keys(form.value).forEach(k => form.value[k] = '')
  } catch (err) {
    if (err.response && err.response.data.message) {
      error.value = err.response.data.message
    } else {
      error.value = 'Registration failed. Please try again later.'
    }
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.custom-alert {
  padding: 0.5rem 1rem;
  font-size: 0.9rem;
}
.nav-pills .nav-link {
  color: #6c757d;
}
.nav-pills .nav-link.active {
  background-color: #0d6efd;
  color: white;
}
</style>
