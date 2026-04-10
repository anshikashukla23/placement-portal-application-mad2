<template>
  <div class="row justify-content-center" style="margin-top: 5vh;">
    <div class="col-md-8 col-lg-7 col-xl-6">
      <div class="card shadow-sm border-0" style="border-radius: 8px;">
        <div class="card-body p-4 p-md-5">
          <h4 class="text-center mb-4 text-dark" style="font-weight: 500;">
            Student Registration
          </h4>
          
          <form @submit.prevent="handleRegister">
            <div class="mb-3">
              <label class="form-label text-dark" style="font-size: 0.85rem;">Full Name (Username)</label>
              <input type="text" class="form-control text-dark" v-model="form.username" required>
            </div>
            
            <div class="mb-3">
              <label class="form-label text-dark" style="font-size: 0.85rem;">Email</label>
              <input type="email" class="form-control text-dark" v-model="form.email" required>
            </div>
            
            <div class="mb-3">
              <label class="form-label text-dark" style="font-size: 0.85rem;">Roll Number</label>
              <input type="text" class="form-control text-dark" v-model="form.roll_number" required>
            </div>
            
            <div class="row mb-3">
              <div class="col-md-6">
                <label class="form-label text-dark" style="font-size: 0.85rem;">Branch</label>
                <input type="text" class="form-control text-dark" v-model="form.branch" required>
              </div>
              <div class="col-md-6 mt-3 mt-md-0">
                <label class="form-label text-dark" style="font-size: 0.85rem;">CGPA</label>
                <input type="number" step="0.01" class="form-control text-dark" v-model="form.cgpa" required>
              </div>
            </div>
            
            <div class="mb-3">
              <label class="form-label text-dark" style="font-size: 0.85rem;">Password</label>
              <input type="password" class="form-control text-dark" v-model="form.password" required>
            </div>
            
            <div class="mb-4">
              <label class="form-label text-dark" style="font-size: 0.85rem;">Confirm Password</label>
              <input type="password" class="form-control text-dark" v-model="confirmPassword" required>
            </div>
            
            <button type="submit" class="btn btn-success w-100" style="border-radius: 4px;" :disabled="loading">
              <span v-if="loading" class="spinner-border spinner-border-sm me-2" role="status"></span>
              Register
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
  roll_number: '',
  branch: '',
  cgpa: '',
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
    const res = await axios.post('http://127.0.0.1:5000/api/auth/register/student', form.value)
    success.value = "Registration successful!"
    setTimeout(() => router.push('/login'), 1500)
  } catch (err) {
    error.value = err.response?.data?.message || "Registration failed"
  } finally {
    loading.value = false
  }
}
</script>
