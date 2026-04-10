<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h2>Company Dashboard</h2>
      <button class="btn btn-outline-secondary" @click="logout">Logout</button>
    </div>
    
    <div class="row">
      <!-- Drives List -->
      <div class="col-lg-7 mb-4"> 
        <div class="card shadow-sm border-0 h-100">
          <div class="card-header bg-white border-bottom-0 d-flex justify-content-between align-items-center pt-4 pb-0">
            <h5 class="mb-0">Your Drives</h5>
          </div>
          <div class="card-body">
            <ul class="list-group list-group-flush">
              <li class="list-group-item px-0" v-for="d in drives" :key="d.id">
                <div class="d-flex justify-content-between align-items-start">
                  <div>
                    <h6 class="mb-1 text-primary">{{ d.title }}</h6>
                    <small class="text-muted">Deadline: {{ d.deadline }}</small>
                  </div>
                  <div>
                    <span class="badge bg-success me-2" v-if="d.status==='Active'">Active</span>
                    <button class="btn btn-sm btn-outline-primary" @click="viewApplications(d.id, d.title)">Applicants</button>
                  </div>
                </div>
              </li>
              <li class="list-group-item px-0 text-center text-muted" v-if="drives.length === 0">
                You haven't posted any drives yet.
              </li>
            </ul>
          </div>
        </div>
      </div>
      
      <div class="col-lg-5 mb-4">
        <div class="card shadow-sm border-0 h-100 bg-light">
          <div class="card-body p-4">
            <h5 class="mb-3">Post a New Drive</h5>
            <form @submit.prevent="createDrive">
              <div class="mb-2">
                <label class="form-label text-muted small">Job Title</label>
                <input type="text" class="form-control form-control-sm" v-model="form.title" required>
              </div>
              <div class="mb-2">
                <label class="form-label text-muted small">Description</label>
                <textarea class="form-control form-control-sm" v-model="form.description" rows="2" required></textarea>
              </div>
              <div class="mb-2">
                <label class="form-label text-muted small">Eligibility Criteria</label>
                <input type="text" class="form-control form-control-sm" v-model="form.eligibility" required placeholder="e.g. B.Tech, CGPA > 7.0">
              </div>
              <div class="mb-3">
                <label class="form-label text-muted small">Deadline</label>
                <input type="date" class="form-control form-control-sm" v-model="form.deadline" required>
              </div>
              <button type="submit" class="btn btn-primary btn-sm w-100" :disabled="loading">Submit Drive</button>
            </form>
          </div>
        </div>
      </div>
    </div>
    
    <div class="card shadow-sm border-0 mt-2" v-if="selectedDrive">
      <div class="card-header bg-white border-bottom-0 pt-4 pb-0 d-flex justify-content-between align-items-center">
        <h5 class="mb-0">Applicants for: <span class="text-primary">{{ selectedDriveTitle }}</span></h5>
        <div>
          <button class="btn btn-sm btn-outline-success me-2" @click="exportCSV(selectedDrive)">Export CSV</button>
          <button class="btn-close" @click="selectedDrive = null"></button>
        </div>
      </div>
      <div class="card-body">
         <div class="table-responsive">
          <table class="table table-hover align-middle mb-0">
            <thead class="table-light">
              <tr>
                <th>Student Name</th>
                <th>CGPA</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="a in applications" :key="a.id">
                <td>{{ a.student_name }}</td>
                <td>{{ a.cgpa }}</td>
                <td>
                  <span class="badge" 
                        :class="{'bg-secondary': a.status === 'applied', 'bg-info': a.status === 'shortlisted', 'bg-success': a.status === 'selected', 'bg-danger': a.status === 'rejected'}">
                    {{ a.status.toUpperCase() }}
                  </span>
                </td>
                <td>
                  <select class="form-select form-select-sm" :value="a.status" @change="updateAppStatus(a.id, $event.target.value)">
                    <option value="applied">Applied</option>
                    <option value="shortlisted">Shortlisted</option>
                    <option value="selected">Selected</option>
                    <option value="rejected">Rejected</option>
                  </select>
                </td>
              </tr>
              <tr v-if="applications.length === 0">
                <td colspan="4" class="text-center text-muted py-3">No applications yet</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
    
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const drives = ref([])
const loading = ref(false)
const applications = ref([])
const selectedDrive = ref(null)
const selectedDriveTitle = ref('')

const form = ref({
  title: '',
  description: '',
  eligibility: '',
  deadline: ''
})

const getAuthHeaders = () => {
  return { headers: { Authorization: `Bearer ${localStorage.getItem('token')}` } }
}

const fetchDrives = async () => {
  try {
    const res = await axios.get('http://127.0.0.1:5000/api/company/drives', getAuthHeaders())
    drives.value = res.data
  } catch (err) {
     if(err.response && err.response.status === 403) alert("Your account might be pending approval.")
  }
}

const createDrive = async () => {
  loading.value = true
  try {
    await axios.post('http://127.0.0.1:5000/api/company/drives', form.value, getAuthHeaders())
    Object.keys(form.value).forEach(k => form.value[k] = '') // clear form
    fetchDrives()
  } catch (err) {
    alert("Failed to create drive. Check if your account is approved.")
  } finally {
    loading.value = false
  }
}

const viewApplications = async (driveId, title) => {
  selectedDrive.value = driveId
  selectedDriveTitle.value = title
  try {
    const res = await axios.get(`http://127.0.0.1:5000/api/company/applications/${driveId}`, getAuthHeaders())
    applications.value = res.data
  } catch (err) {
    console.error(err)
  }
}

const exportCSV = async (driveId) => {
  try {
    const res = await axios.post(`http://127.0.0.1:5000/api/company/applications/${driveId}/export`, {}, getAuthHeaders())
    alert("Export Task Queued! Notification will appear when ready.")
    
    if (res.data.task_id) {
       const interval = setInterval(async () => {
         try {
           const statusRes = await axios.get(`http://127.0.0.1:5000/api/task_status/${res.data.task_id}`)
           if (statusRes.data.state === 'SUCCESS') {
             clearInterval(interval)
             alert("CSV export completed successfully! Check your email and backend folder.")
           } else if (statusRes.data.state === 'FAILURE') {
             clearInterval(interval)
             alert("CSV export failed.")
           }
         } catch(e) {
           clearInterval(interval)
         }
       }, 2000)
    }
  } catch (err) {
    alert("Failed to start export task")
  }
}

const updateAppStatus = async (appId, newStatus) => {
  try {
    await axios.put(`http://127.0.0.1:5000/api/company/application/${appId}/status`, { status: newStatus }, getAuthHeaders())
    const res = await axios.get(`http://127.0.0.1:5000/api/company/applications/${selectedDrive.value}`, getAuthHeaders())
    applications.value = res.data
  } catch (err) {
    alert("Failed to update status")
  }
}

const logout = () => {
  localStorage.removeItem('token')
  localStorage.removeItem('role')
  router.push('/login')
}

onMounted(() => {
  fetchDrives()
})
</script>
