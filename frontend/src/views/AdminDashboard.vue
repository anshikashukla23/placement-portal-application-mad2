<template>
  <div class="mt-2">
    <h3 class="mb-4 text-dark" style="font-weight: 500;">Admin Dashboard</h3>
    
    <div class="row mb-5 text-center text-white">
      <div class="col-md-3 mb-3">
        <div class="card bg-primary border-0 rounded-1 shadow-sm py-2">
          <div class="card-body"> 
            <h2 class="display-6 fw-bold mb-1">{{ stats.students || 0 }}</h2>
            <div class="small">Students</div>
          </div>
        </div>
      </div>
      <div class="col-md-3 mb-3">
        <div class="card bg-success border-0 rounded-1 shadow-sm py-2">
          <div class="card-body">
            <h2 class="display-6 fw-bold mb-1">{{ stats.companies || 0 }}</h2>
            <div class="small">Companies</div>
          </div>
        </div>
      </div>
      <div class="col-md-3 mb-3">
        <div class="card bg-warning text-dark border-0 rounded-1 shadow-sm py-2">
          <div class="card-body">
            <h2 class="display-6 fw-bold mb-1">{{ stats.drives || 0 }}</h2>
            <div class="small">Drives</div>
          </div>
        </div>
      </div>
      <div class="col-md-3 mb-3">
        <div class="card bg-danger border-0 rounded-1 shadow-sm py-2">
          <div class="card-body">
            <h2 class="display-6 fw-bold mb-1">{{ stats.applications || 0 }}</h2>
            <div class="small">Applications</div>
          </div>
        </div>
      </div>
    </div>

    <div class="row mb-4">
      <div class="col-lg-6 mb-4">
        <div class="card border-0 shadow-sm rounded-1 h-100">
          <div class="card-header bg-warning text-dark border-0 py-2">
            <h6 class="mb-0 fw-bold">Pending Company Approvals ({{ pendingCompanies.length }})</h6>
          </div>
          <div class="card-body p-0">
            <div class="table-responsive">
              <table class="table table-borderless table-hover align-middle mb-0" style="font-size: 0.9rem;">
                <thead class="border-bottom">
                  <tr>
                    <th class="ps-3">Company Name</th>
                    <th>Website</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="c in pendingCompanies" :key="c.id" class="border-bottom">
                    <td class="ps-3 text-secondary">{{ c.name }}</td>
                    <td class="text-secondary">{{ c.website }}</td>
                    <td>
                      <button class="btn btn-sm btn-success me-1 px-3 rounded-1" @click="updateCompanyStatus(c.id, 'Approved')">✓ Approve</button>
                      <button class="btn btn-sm btn-danger px-3 rounded-1" @click="updateCompanyStatus(c.id, 'Rejected')">✗ Reject</button>
                    </td>
                  </tr>
                  <tr v-if="pendingCompanies.length === 0">
                    <td colspan="3" class="text-center text-muted py-4">No pending companies.</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>

      <div class="col-lg-6 mb-4">
        <div class="card border-0 shadow-sm rounded-1 h-100">
          <div class="card-header bg-info text-white border-0 py-2">
            <h6 class="mb-0 fw-bold">Pending Drive Approvals ({{ pendingDrives.length }})</h6>
          </div>
          <div class="card-body p-0">
            <div class="table-responsive">
              <table class="table table-borderless table-hover align-middle mb-0" style="font-size: 0.9rem;">
                <thead class="border-bottom">
                  <tr>
                    <th class="ps-3">Job Title</th>
                    <th>Company</th>
                    <th>Actions</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="d in pendingDrives" :key="d.id" class="border-bottom">
                    <td class="ps-3 text-secondary">{{ d.title }}</td>
                    <td class="text-secondary">{{ d.company }}</td>
                    <td>
                      <button class="btn btn-sm btn-success me-1 px-3 rounded-1" @click="updateDriveStatus(d.id, 'Active')">✓ Approve</button>
                      <button class="btn btn-sm btn-danger px-3 rounded-1" @click="updateDriveStatus(d.id, 'Closed')">✗ Reject</button>
                    </td>
                  </tr>
                  <tr v-if="pendingDrives.length === 0">
                    <td colspan="3" class="text-center text-muted py-4">No pending drives.</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div class="d-flex flex-wrap gap-2">
      <router-link to="/admin/companies" class="btn btn-outline-primary rounded-1 px-3">Manage Companies</router-link>
      <router-link to="/admin/students" class="btn btn-outline-primary rounded-1 px-3">Manage Students</router-link>
      <router-link to="/admin/drives" class="btn btn-outline-primary rounded-1 px-3">Manage Drives</router-link>
      <router-link to="/admin/applications" class="btn btn-outline-info rounded-1 px-3">View All Applications</router-link>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const stats = ref({})
const allCompanies = ref([])
const allDrives = ref([])

const pendingCompanies = computed(() => allCompanies.value.filter(c => c.status === 'Pending'))
const pendingDrives = computed(() => allDrives.value.filter(d => d.status === 'Pending'))

const getAuthHeaders = () => {
  return { headers: { Authorization: `Bearer ${localStorage.getItem('token')}` } }
}

const fetchData = async () => {
  try {
    const statsRes = await axios.get('http://127.0.0.1:5000/api/admin/stats', getAuthHeaders())
    stats.value = statsRes.data
    
    const compRes = await axios.get('http://127.0.0.1:5000/api/admin/companies', getAuthHeaders())
    allCompanies.value = compRes.data
    
    const driveRes = await axios.get('http://127.0.0.1:5000/api/admin/drives', getAuthHeaders())
    allDrives.value = driveRes.data
  } catch (err) {
    if(err.response && err.response.status === 401) {
       router.push('/login')
    }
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

const updateDriveStatus = async (id, status) => {
  try {
    await axios.put(`http://127.0.0.1:5000/api/admin/drive/${id}/status`, { status }, getAuthHeaders())
    fetchData()
  } catch (err) {
    alert("Updating failed")
  }
}

onMounted(() => {
  fetchData()
})
</script>
