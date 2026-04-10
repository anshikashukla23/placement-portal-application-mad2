<template>
  <div class="mt-2">
    <div class="d-flex align-items-center mb-4">
      <h3 class="mb-0 text-dark me-2" style="font-weight: 500;">🏢</h3>
      <h3 class="mb-0 text-dark" style="font-weight: 500;">Manage Companies</h3>
    </div>
    
    <div class="card shadow-sm border-0 rounded-1">
      <div class="card-body p-4">
        <div class="d-flex gx-2 mb-4">
          <input type="text" class="form-control me-2" placeholder="Search by company name..." v-model="searchQuery">
          <button class="btn btn-primary px-5 rounded-1">Search</button>
        </div>

        <div class="table-responsive">
          <table class="table table-borderless table-hover align-middle" style="font-size: 0.9rem;">
            <thead class="border-bottom">
              <tr>
                <th class="ps-2">ID</th>
                <th>Company Name</th>
                <th>Email</th>
                <th>HR Contact</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="c in filteredCompanies" :key="c.id" class="border-bottom">
                <td class="ps-2 text-secondary">{{ c.id }}</td>
                <td class="text-secondary">{{ c.name }}</td>
                <td class="text-secondary">{{ c.email }}</td>
                <td class="text-secondary">{{ c.hr_contact }}</td>
                <td>
                  <span class="badge px-3 py-1" 
                        :class="{'bg-warning text-dark': c.status === 'Pending', 'bg-success': c.status === 'Approved', 'bg-danger': c.status === 'Rejected'}"
                        style="border-radius: 4px;">
                    {{ c.status === 'Pending' ? 'Pending' : 'Approved' }}
                  </span>
                </td>
                <td>
                  <div class="d-flex gap-1">
                    <button v-if="c.status === 'Pending'" class="btn btn-sm btn-success rounded-1 px-2 py-0" style="font-size: 0.8rem;" @click="updateCompanyStatus(c.id, 'Approved')">Approve</button>
                    <button class="btn btn-sm btn-warning text-dark rounded-1 px-3 py-0" style="font-size: 0.8rem;">Edit</button>
                    <button class="btn btn-sm btn-secondary rounded-1 px-2 py-0" style="font-size: 0.8rem;" @click="blacklistCompany(c.user_id)">Blacklist</button>
                    <button class="btn btn-sm btn-danger rounded-1 px-2 py-0" style="font-size: 0.8rem;" @click="deleteCompany(c.id)">Delete</button>
                  </div>
                </td>
              </tr>
              <tr v-if="filteredCompanies.length === 0">
                <td colspan="6" class="text-center text-muted py-4">No companies found.</td>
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
const companies = ref([])
const searchQuery = ref('')

const filteredCompanies = computed(() => {
  if (!searchQuery.value) return companies.value
  return companies.value.filter(c => c.name.toLowerCase().includes(searchQuery.value.toLowerCase()))
})

const getAuthHeaders = () => {
  return { headers: { Authorization: `Bearer ${localStorage.getItem('token')}` } }
}

const fetchData = async () => {
  try {
    const res = await axios.get('http://127.0.0.1:5000/api/admin/companies', getAuthHeaders())
    companies.value = res.data
  } catch (err) {
    if(err.response && err.response.status === 401) router.push('/login')
  }
}

const updateCompanyStatus = async (id, status) => {
  try {
    await axios.put(`http://127.0.0.1:5000/api/admin/company/${id}/status`, { status }, getAuthHeaders())
    fetchData()
  } catch (err) {
    alert("Updating failed")
  }
}

const blacklistCompany = async (user_id) => {
  try {
    await axios.put(`http://127.0.0.1:5000/api/admin/user/${user_id}/status`, { active: false }, getAuthHeaders())
    alert("Company blacklisted.")
    fetchData()
  } catch(err) {
      alert("Failed to update user access")
  }
}

const deleteCompany = async (id) => {
  if (!confirm("Are you sure you want to delete this company?")) return
  try {
    await axios.delete(`http://127.0.0.1:5000/api/admin/company/${id}`, getAuthHeaders())
    fetchData()
  } catch(err) {
    alert("Failed to delete company")
  }
}

onMounted(() => {
  fetchData()
})
</script>
