<template>
  <div class="mt-2">
    <div class="d-flex align-items-center mb-4">
      <h3 class="mb-0 text-dark me-2" style="font-weight: 500;">🎓</h3>
      <h3 class="mb-0 text-dark" style="font-weight: 500;">Manage Students</h3>
    </div>
    
    <div class="card shadow-sm border-0 rounded-1">
      <div class="card-body p-4">
        <div class="d-flex gx-2 mb-4">
          <input type="text" class="form-control me-2" placeholder="Search by name, roll number, or branch..." v-model="searchQuery">
          <button class="btn btn-primary px-5 rounded-1">Search</button>
        </div>

        <div class="table-responsive">
          <table class="table table-borderless table-hover align-middle" style="font-size: 0.9rem;">
            <thead class="border-bottom">
              <tr>
                <th class="ps-2">ID</th>
                <th>Name</th>
                <th>Roll Number</th>
                <th>Branch</th>
                <th>CGPA</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="s in filteredStudents" :key="s.id" class="border-bottom">
                <td class="ps-2 text-secondary">{{ s.id }}</td>
                <td class="text-secondary fw-semibold">{{ s.name }}<br><small class="text-muted fw-normal">{{ s.email }}</small></td>
                <td class="text-secondary">{{ s.roll_number }}</td>
                <td class="text-secondary">{{ s.branch }}</td>
                <td class="text-secondary">{{ s.cgpa }}</td>
                <td>
                  <span class="badge px-3 py-1" 
                        :class="s.active ? 'bg-success' : 'bg-danger'"
                        style="border-radius: 4px;">
                    {{ s.active ? 'Active' : 'Blacklisted' }}
                  </span>
                </td>
                <td>
                  <div class="d-flex gap-1">
                    <button v-if="s.active" class="btn btn-sm btn-secondary rounded-1 px-2 py-0" style="font-size: 0.8rem;" @click="toggleAccess(s.user_id, false)">Blacklist</button>
                    <button v-else class="btn btn-sm btn-success rounded-1 px-3 py-0" style="font-size: 0.8rem;" @click="toggleAccess(s.user_id, true)">Restore</button>
                    <button class="btn btn-sm btn-danger rounded-1 px-2 py-0" style="font-size: 0.8rem;" @click="deleteStudent(s.id)">Delete</button>
                  </div>
                </td>
              </tr>
              <tr v-if="filteredStudents.length === 0">
                <td colspan="7" class="text-center text-muted py-4">No students found.</td>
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
const students = ref([])
const searchQuery = ref('')

const filteredStudents = computed(() => {
  if (!searchQuery.value) return students.value
  const q = searchQuery.value.toLowerCase()
  return students.value.filter(s => 
    s.name.toLowerCase().includes(q) || 
    s.roll_number.toLowerCase().includes(q) ||
    s.branch.toLowerCase().includes(q)
  )
})

const getAuthHeaders = () => {
  return { headers: { Authorization: `Bearer ${localStorage.getItem('token')}` } }
}

const fetchData = async () => {
  try {
    const res = await axios.get('http://127.0.0.1:5000/api/admin/students', getAuthHeaders())
    students.value = res.data
  } catch (err) {
    if(err.response && err.response.status === 401) router.push('/login')
  }
}

const toggleAccess = async (user_id, status) => {
  try {
    await axios.put(`http://127.0.0.1:5000/api/admin/user/${user_id}/status`, { active: status }, getAuthHeaders())
    fetchData()
  } catch(err) {
      alert("Failed to update status")
  }
}

const deleteStudent = async (id) => {
  if (!confirm("Are you sure you want to delete this student?")) return
  try {
    await axios.delete(`http://127.0.0.1:5000/api/admin/student/${id}`, getAuthHeaders())
    fetchData()
  } catch(err) {
    alert("Failed to delete student")
  }
}

onMounted(() => {
  fetchData()
})
</script>
