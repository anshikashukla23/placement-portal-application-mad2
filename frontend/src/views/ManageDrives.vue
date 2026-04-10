<template>
  <div class="mt-2">
    <div class="d-flex align-items-center mb-4">
      <h3 class="mb-0 text-dark me-2" style="font-weight: 500;">💼</h3>
      <h3 class="mb-0 text-dark" style="font-weight: 500;">Manage Placement Drives</h3> 
    </div>
    
    <div class="card shadow-sm border-0 rounded-1">
      <div class="card-body p-4">
        <div class="d-flex gx-2 mb-4">
          <input type="text" class="form-control me-2" placeholder="Search by job title or company..." v-model="searchQuery">
          <button class="btn btn-primary px-5 rounded-1">Search</button>
        </div>

        <div class="table-responsive">
          <table class="table table-borderless table-hover align-middle" style="font-size: 0.9rem;">
            <thead class="border-bottom">
              <tr>
                <th class="ps-2">ID</th>
                <th>Job Title</th>
                <th>Company</th>
                <th>Eligibility</th>
                <th>Deadline</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="d in filteredDrives" :key="d.id" class="border-bottom">
                <td class="ps-2 text-secondary">{{ d.id }}</td>
                <td class="text-secondary fw-semibold">{{ d.title }}</td>
                <td class="text-secondary">{{ d.company }}</td>
                <td class="text-secondary"><small>{{ d.eligibility }}</small></td>
                <td class="text-secondary">{{ d.deadline }}</td>
                <td>
                  <span class="badge px-3 py-1" 
                        :class="{'bg-warning text-dark': d.status === 'Pending', 'bg-success': d.status === 'Active', 'bg-danger': d.status === 'Closed'}"
                        style="border-radius: 4px;">
                    {{ d.status }}
                  </span>
                </td>
                <td>
                  <div class="d-flex gap-1">
                    <button v-if="d.status === 'Pending'" class="btn btn-sm btn-success rounded-1 px-2 py-0" style="font-size: 0.8rem;" @click="updateStatus(d.id, 'Active')">Approve</button>
                    <button v-if="d.status === 'Active'" class="btn btn-sm btn-secondary rounded-1 px-2 py-0" style="font-size: 0.8rem;" @click="updateStatus(d.id, 'Closed')">Close</button>
                    <button class="btn btn-sm btn-danger rounded-1 px-2 py-0" style="font-size: 0.8rem;" @click="deleteDrive(d.id)">Delete</button>
                  </div>
                </td>
              </tr>
              <tr v-if="filteredDrives.length === 0">
                <td colspan="7" class="text-center text-muted py-4">No placement drives found.</td>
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
const drives = ref([])
const searchQuery = ref('')

const filteredDrives = computed(() => {
  if (!searchQuery.value) return drives.value
  const q = searchQuery.value.toLowerCase()
  return drives.value.filter(d => 
    d.title.toLowerCase().includes(q) || 
    d.company.toLowerCase().includes(q)
  )
})

const getAuthHeaders = () => {
  return { headers: { Authorization: `Bearer ${localStorage.getItem('token')}` } }
}

const fetchData = async () => {
  try {
    const res = await axios.get('http://127.0.0.1:5000/api/admin/drives', getAuthHeaders())
    drives.value = res.data
  } catch (err) {
    if(err.response && err.response.status === 401) router.push('/login')
  }
}

const updateStatus = async (id, status) => {
  try {
    await axios.put(`http://127.0.0.1:5000/api/admin/drive/${id}/status`, { status }, getAuthHeaders())
    fetchData()
  } catch(err) {
      alert("Failed to update status")
  }
}

const deleteDrive = async (id) => {
  if (!confirm("Are you sure you want to delete this drive?")) return
  try {
    await axios.delete(`http://127.0.0.1:5000/api/admin/drive/${id}`, getAuthHeaders())
    fetchData()
  } catch(err) {
    alert("Failed to delete drive")
  }
}

onMounted(() => {
  fetchData()
})
</script>
