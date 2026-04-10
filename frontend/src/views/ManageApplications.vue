<template>
  <div class="mt-2">
    <div class="d-flex align-items-center mb-4">
      <h3 class="mb-0 text-dark me-2" style="font-weight: 500;">📄</h3>
      <h3 class="mb-0 text-dark" style="font-weight: 500;">Manage All Applications</h3>
    </div>
    
    <div class="card shadow-sm border-0 rounded-1">
      <div class="card-body p-4">
        <div class="d-flex gx-2 mb-4">
          <input type="text" class="form-control me-2" placeholder="Search by student name, roll number, or company..." v-model="searchQuery">
          <button class="btn btn-primary px-5 rounded-1">Search</button>
        </div>

        <div class="table-responsive">
          <table class="table table-borderless table-hover align-middle" style="font-size: 0.9rem;">
            <thead class="border-bottom">
              <tr>
                <th class="ps-2">ID</th>
                <th>Student</th>
                <th>Company & Drive</th>
                <th>Applied On</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="a in filteredApps" :key="a.id" class="border-bottom">
                <td class="ps-2 text-secondary">{{ a.id }}</td>
                <td class="text-secondary fw-semibold">{{ a.student_name }}<br><small class="text-muted fw-normal">{{ a.roll_number }}</small></td>
                <td class="text-secondary"><strong>{{ a.company_name }}</strong><br><small class="text-muted">{{ a.drive_title }}</small></td>
                <td class="text-secondary">{{ a.applied_on }}</td>
                <td>
                  <span class="badge px-3 py-1" 
                        :class="{
                          'bg-info text-white': a.status === 'applied', 
                          'bg-success': a.status === 'accepted', 
                          'bg-danger': a.status === 'rejected'
                        }"
                        style="border-radius: 4px;">
                    {{ a.status.toUpperCase() }}
                  </span>
                </td>
              </tr>
              <tr v-if="filteredApps.length === 0">
                <td colspan="5" class="text-center text-muted py-4">No applications found.</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const applications = ref([])
const searchQuery = ref('')

const filteredApps = computed(() => {
  if (!searchQuery.value) return applications.value
  const q = searchQuery.value.toLowerCase()
  return applications.value.filter(a => 
    a.student_name.toLowerCase().includes(q) || 
    a.roll_number.toLowerCase().includes(q) ||
    a.company_name.toLowerCase().includes(q) ||
    a.drive_title.toLowerCase().includes(q)
  )
})

const getAuthHeaders = () => {
  return { headers: { Authorization: `Bearer ${localStorage.getItem('token')}` } }
}

const fetchData = async () => {
  try {
    const res = await axios.get('http://127.0.0.1:5000/api/admin/applications', getAuthHeaders())
    applications.value = res.data
  } catch (err) {
    if(err.response && err.response.status === 401) router.push('/login')
  }
}

onMounted(() => {
  fetchData()
})
</script>
