<template>
  <div class="row justify-content-center" style="margin-top: 5vh;">
    <div class="col-md-8 col-lg-7 col-xl-6">
      <div class="card shadow-sm border-0" style="border-radius: 8px;">
        <div class="card-body p-4 p-md-5">
          <h4 class="text-center mb-4 text-dark" style="font-weight: 500;">
            Company Registration
          </h4>
          
          <form @submit.prevent="handleRegister">
            <div class="mb-3">
              <label class="form-label text-dark" style="font-size: 0.85rem;">Company Name</label>
              <input type="text" class="form-control text-dark" v-model="form.name" required>
            </div>
            
            <div class="mb-3">
              <label class="form-label text-dark" style="font-size: 0.85rem;">Email</label>
              <input type="email" class="form-control text-dark" v-model="form.email" required>
            </div>
            
            <div class="mb-3">
              <label class="form-label text-dark" style="font-size: 0.85rem;">HR Contact Name</label>
              <input type="text" class="form-control text-dark" v-model="form.username" required>
            </div>
            
            <div class="mb-3">
              <label class="form-label text-dark" style="font-size: 0.85rem;">Website URL</label>
              <input type="url" class="form-control text-dark" v-model="form.website" placeholder="https://example.com" required>
            </div>
            
            <div class="mb-3">
              <label class="form-label text-dark" style="font-size: 0.85rem;">Password</label>
              <input type="password" class="form-control text-dark" v-model="form.password" required>
            </div>
            
            <div class="mb-4">
              <label class="form-label text-dark" style="font-size: 0.85rem;">Confirm Password</label>
              <input type="password" class="form-control text-dark" v-model="confirmPassword" required>
            </div>
            
            <button type="submit" class="btn btn-primary w-100" style="border-radius: 4px;" :disabled="loading">
              <span v-if="loading" class="spinner-border spinner-border-sm me-2" role="status"></span>
              Register Company
            </button>
            
            <div v-if="error" class="alert alert-danger mt-3" style="font-size: 0.85rem;" role="alert">
              {{ error }}
            </div>
            <div v-if="success" class="alert alert-success mt-3" style="font-size: 0.85rem;" role="alert">
              {{ success }} <router-link to="/login" class="alert-link">Login here</router-link>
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
const form = ref({
  username: '',
  email: '',
  name: '',
  website: '',
  password: ''
})
const confirmPassword = ref('')
const error = ref('')
const success = ref('')
const loading = ref(false)

const handleRegister = async () => {
  if (form.value.password !== confirmPassword.value) {
    error.value = "Passwords do not match"
    return
  }
  loading.value = true
  error.value = ''
  
  try {
    const res = await axios.post('http://127.0.0.1:5000/api/auth/register/company', form.value)
    success.value = "Registration successful! Waiting for admin approval."
    setTimeout(() => router.push('/login'), 2500)
  } catch (err) {
    error.value = err.response?.data?.message || "Registration failed"
  } finally {
    loading.value = false
  }
}
</script>
