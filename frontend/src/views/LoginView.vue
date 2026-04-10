<template>
  <div class="row justify-content-center" style="margin-top: 5vh;">
    <div class="col-md-6 col-lg-5 col-xl-4">
      <div class="card shadow-sm border-0" style="border-radius: 8px;">
        <div class="card-body p-4 p-md-5">
          <h3 class="text-center mb-4 text-dark" style="font-weight: 500;">
            <span style="margin-right: 8px;">🔒</span> Login
          </h3>
          
          <form @submit.prevent="handleLogin">
            <div class="mb-3">
              <label class="form-label text-dark" style="font-size: 0.9rem;">Role</label>
              <select class="form-select text-dark" v-model="role" required>
                <option value="" disabled>Select your role</option>
                <option value="admin">Admin</option>
                <option value="student">Student</option>
                <option value="company">Company</option>
              </select>
            </div>
            
            <div class="mb-3">
              <label class="form-label text-dark" style="font-size: 0.9rem;">Email</label>
              <input type="email" class="form-control text-dark" v-model="email" required placeholder="Enter your email">
            </div>
            
            <div class="mb-4">
              <label class="form-label text-dark" style="font-size: 0.9rem;">Password</label>
              <input type="password" class="form-control text-dark" v-model="password" required placeholder="Enter your password">
            </div>
            
            <button type="submit" class="btn btn-primary w-100" style="border-radius: 4px;" :disabled="loading">
              <span v-if="loading" class="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
              Login
            </button>
            
            <div v-if="error" class="alert alert-danger mt-3 custom-alert" role="alert">
              {{ error }}
            </div>
            
            <div class="text-center mt-4" style="font-size: 0.85rem;">
              <router-link to="/register/company" class="text-decoration-none">Register as Company</router-link>
              <span class="mx-2 text-muted">|</span>
              <router-link to="/register/student" class="text-decoration-none">Register as Student</router-link>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const role = ref('admin') 
const email = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)

const handleLogin = async () => {
  loading.value = true
  error.value = ''
  try {
    const res = await axios.post('http://127.0.0.1:5000/api/auth/login', {
      email: email.value,
      password: password.value,
      role: role.value
    })
    localStorage.setItem('token', res.data.token)
    localStorage.setItem('role', res.data.role)
    // Redirect based on role
    if(res.data.role === 'admin') router.push('/admin')
    else if(res.data.role === 'company') router.push('/company')
    else router.push('/student')
  } catch (err) {
    if (err.response && err.response.data.message) {
      error.value = err.response.data.message
    } else {
      error.value = 'An error occurred during login.'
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
input::placeholder {
  font-size: 0.9rem;
  color: #999;
}
select {
  font-size: 0.95rem;
}
.card {
  background-color: #ffffff;
}
</style>
