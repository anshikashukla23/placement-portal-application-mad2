<template>
  <div class="mt-2">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div class="d-flex align-items-center">
        <h3 class="mb-0 text-dark me-2" style="font-weight: 500;">🎓</h3>
        <h3 class="mb-0 text-dark" v-if="profile" style="font-weight: 500;">Welcome, {{ profile.username }}</h3>
      </div>
      <button class="btn btn-outline-danger btn-sm" @click="logout" style="border-radius: 4px;">Logout</button>
    </div>
    
    <div class="row">
      <div class="col-lg-4 mb-4">
        <div class="card shadow-sm border-0 rounded-1 mb-4"> 
          <div class="card-body p-4">
            <div class="d-flex justify-content-between align-items-center mb-3">
              <h6 class="mb-0 fw-bold px-1 text-primary">Your Profile</h6>
              <button class="btn btn-sm btn-light px-3 py-1" style="font-size: 0.8rem; border-radius: 4px;" @click="editingProfile = !editingProfile">
                 {{ editingProfile ? 'Cancel' : 'Edit' }}
              </button>
            </div>
            
            <div v-if="!editingProfile && profile" class="px-1 text-secondary" style="font-size: 0.9rem;">
              <div class="mb-2"><strong>Email:</strong><br/>{{ profile.email }}</div>
              <div class="mb-2"><strong>Roll Number:</strong><br/>{{ profile.roll_number }}</div>
              <div class="mb-2"><strong>Branch:</strong><br/>{{ profile.branch }}</div>
              <div class="mb-2"><strong>Current CGPA:</strong><br/><span class="badge bg-light text-dark px-2 border">{{ profile.cgpa }}</span></div>
              <div v-if="profile.resume_link" class="mb-1 mt-3">
                <a :href="profile.resume_link" target="_blank" class="btn btn-sm btn-outline-secondary w-100 rounded-1">View Saved Resume</a>
              </div>
            </div>
            
            <form v-if="editingProfile" @submit.prevent="updateProfile" class="px-1">
              <div class="mb-2">
                <label class="form-label mb-1" style="font-size: 0.8rem;">Username</label>
                <input type="text" class="form-control form-control-sm" v-model="editForm.username" required>
              </div>
              <div class="mb-2">
                <label class="form-label mb-1" style="font-size: 0.8rem;">Email</label>
                <input type="email" class="form-control form-control-sm" v-model="editForm.email" required>
              </div>
              <div class="mb-2">
                <label class="form-label mb-1" style="font-size: 0.8rem;">Roll Number</label>
                <input type="text" class="form-control form-control-sm" v-model="editForm.roll_number" required>
              </div>
              <div class="mb-2">
                <label class="form-label mb-1" style="font-size: 0.8rem;">Branch</label>
                <input type="text" class="form-control form-control-sm" v-model="editForm.branch" required>
              </div>
              <div class="mb-2">
                <label class="form-label mb-1" style="font-size: 0.8rem;">CGPA</label>
                <input type="number" step="0.01" class="form-control form-control-sm" v-model="editForm.cgpa" required>
              </div>
              <div class="mb-3">
                <label class="form-label mb-1" style="font-size: 0.8rem;">Resume Link (URL)</label>
                <input type="url" class="form-control form-control-sm" v-model="editForm.resume_link">
              </div>
              <button type="submit" class="btn btn-sm btn-primary w-100 rounded-1">Save Profile</button>
            </form>
          </div>
        </div>
        
        <div class="card shadow-sm border-0 rounded-1">
          <div class="card-header bg-white border-bottom-0 pt-4 pb-2 d-flex justify-content-between align-items-center">
             <h6 class="mb-0 fw-bold text-dark">My Applications</h6>
             <button v-if="applications.length > 0" class="btn btn-sm btn-outline-success py-0 px-2" style="font-size: 0.75rem;" @click="exportCSV">Export CSV</button>
          </div>
          <div class="card-body p-0">
             <ul class="list-group list-group-flush mt-1" style="font-size: 0.9rem;">
               <li class="list-group-item px-4 py-3 border-bottom" v-for="a in applications" :key="a.id">
                 <div class="d-flex justify-content-between mb-1">
                   <strong class="text-secondary">{{ a.company_name }}</strong>
                   <span class="badge py-1 px-2" style="border-radius: 4px;"
                        :class="{'bg-info text-white': a.status === 'applied', 'bg-warning text-dark': a.status === 'shortlisted', 'bg-success': a.status === 'selected', 'bg-danger': a.status === 'rejected'}">
                    {{ a.status.toUpperCase() }}
                  </span>
                 </div>
                 <div class="text-muted" style="font-size: 0.85rem;">{{ a.drive_title }}</div>
               </li>
               <li class="list-group-item p-4 text-center text-muted" v-if="applications.length === 0">
                 You haven't applied anywhere yet.
               </li>
             </ul>
          </div>
        </div>
      </div>
      
      <div class="col-lg-8 mb-4">
        <div class="card shadow-sm border-0 rounded-1 h-100">
          <div class="card-header bg-white border-bottom-0 pt-4 pb-3 px-4">
            <h6 class="mb-3 fw-bold text-dark">Active Placement Drives</h6>
            <div class="d-flex">
              <input type="text" class="form-control me-2" style="font-size: 0.9rem;" placeholder="Search active jobs by title or company..." v-model="searchQuery">
            </div>
          </div>
          <div class="card-body p-0">
            <div class="table-responsive px-4 pb-4">
               <table class="table table-borderless align-middle mb-0" style="font-size: 0.9rem;">
                 <tbody>
                   <tr v-for="d in filteredDrives" :key="d.id" class="border-bottom">
                     <td class="py-3 ps-0">
                        <strong class="text-dark" style="font-size: 1.05rem;">{{ d.company }}</strong><br>
                        <span class="text-secondary">{{ d.title }}</span>
                        <p class="mb-1 text-muted mt-2" style="font-size: 0.85rem;">{{ d.description }}</p>
                        <span class="badge bg-light text-secondary border px-2 py-1 mt-1 fw-normal">Eligibility: {{ d.eligibility }}</span>
                     </td>
                     <td class="py-3 text-end" style="width: 150px;">
                        <span class="d-block text-danger fw-semibold mb-2" style="font-size: 0.8rem;">Deadline: {{ d.deadline }}</span>
                        <button class="btn btn-sm rounded-1 px-4 py-1" 
                                :class="hasApplied(d.id) ? 'btn-secondary text-white disabled' : (isEligible(d.eligibility, profile?.cgpa) ? 'btn-primary' : 'btn-danger disabled')" 
                                @click="isEligible(d.eligibility, profile?.cgpa) && !hasApplied(d.id) ? apply(d.id) : null"
                                :disabled="!isEligible(d.eligibility, profile?.cgpa) || hasApplied(d.id)">
                          {{ hasApplied(d.id) ? 'Applied' : (isEligible(d.eligibility, profile?.cgpa) ? 'Apply Now' : 'Ineligible') }}
                        </button>
                     </td>
                   </tr>
                   <tr v-if="filteredDrives.length === 0">
                     <td colspan="2" class="text-center text-muted py-5">
                       No active drives match your search right now.
                     </td>
                   </tr>
                 </tbody>
               </table>
            </div>
          </div>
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
const profile = ref(null)
const drives = ref([])
const applications = ref([])

const searchQuery = ref('')
const editingProfile = ref(false)
const editForm = ref({
  username: '',
  email: '',
  roll_number: '',
  branch: '',
  cgpa: '',
  resume_link: ''
})

const getAuthHeaders = () => {
  return { headers: { Authorization: `Bearer ${localStorage.getItem('token')}` } }
}

const fetchData = async () => {
  try {
    const profRes = await axios.get('http://127.0.0.1:5000/api/student/profile', getAuthHeaders())
    profile.value = profRes.data
    editForm.value.username = profile.value.username
    editForm.value.email = profile.value.email
    editForm.value.roll_number = profile.value.roll_number
    editForm.value.branch = profile.value.branch
    editForm.value.cgpa = profile.value.cgpa
    editForm.value.resume_link = profile.value.resume_link || ''
    
    const driveRes = await axios.get('http://127.0.0.1:5000/api/student/drives', getAuthHeaders())
    drives.value = driveRes.data
    
    const appRes = await axios.get('http://127.0.0.1:5000/api/student/applications', getAuthHeaders())
    applications.value = appRes.data
  } catch (err) {
    console.error(err)
  }
}

const filteredDrives = computed(() => {
  const query = searchQuery.value.toLowerCase()
  if (!query) return drives.value
  return drives.value.filter(d => 
    d.title.toLowerCase().includes(query) || 
    d.company.toLowerCase().includes(query) ||
    d.eligibility.toLowerCase().includes(query)
  )
})

const updateProfile = async () => {
  try {
    await axios.put('http://127.0.0.1:5000/api/student/profile', editForm.value, getAuthHeaders())
    alert("Profile updated successfully!")
    editingProfile.value = false
    fetchData()
  } catch(err) {
    alert(err.response?.data?.message || "Error updating profile")
  }
}

const logout = () => {
  localStorage.removeItem('token')
  localStorage.removeItem('role')
  router.push('/login')
}

const exportCSV = async () => {
  try {
    const res = await axios.post('http://127.0.0.1:5000/api/student/applications/export', {}, getAuthHeaders())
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
     alert("Error triggering export")
  }
}

const apply = async (drive_id) => {
  applications.value.push({ drive_id, status: 'processing', company_name: '', drive_title: '' })
  try {
    await axios.post('http://127.0.0.1:5000/api/student/applications', { drive_id }, getAuthHeaders())
    alert("Applied successfully!")
    fetchData()
  } catch (err) {
    // Revert optimistic update on error
    applications.value = applications.value.filter(app => app.drive_id !== drive_id || app.status !== 'processing')
    alert(err.response?.data?.message || "Error applying")
  }
}

const hasApplied = (drive_id) => {
  return applications.value.some(app => app.drive_id === drive_id)
}

const isEligible = (eligibilityStr, studentCgpa) => {
  if (!eligibilityStr || !studentCgpa) return true;
  const match = eligibilityStr.match(/(?:cgpa[^\d]*([0-9.]+))|(?:([0-9.]+)[^\d]*cgpa)/i);
  let requiredCgpa = null;
  if (match) {
    requiredCgpa = parseFloat(match[1] || match[2]);
  } else {
    // Look for standalone floats between 0 to 10
    const numMatch = eligibilityStr.match(/\b([0-9](\.[0-9]+)?|10(\.0+)?)\b/g);
    if (numMatch && numMatch.length > 0) {
      requiredCgpa = parseFloat(numMatch[numMatch.length - 1]);
    }
  }
  
  if (requiredCgpa !== null) {
    return parseFloat(studentCgpa) >= requiredCgpa;
  }
  return true;
}

onMounted(() => {
  fetchData()
})
</script>
