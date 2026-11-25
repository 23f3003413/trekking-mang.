
<template>
  <div class="dashboard">
    <aside class="sidebar">
      <h2>TrekManager</h2>
      <nav>
        <router-link to="/trekker">Dashboard</router-link>
        <router-link to="/trekker/treks">Browse Treks</router-link>
        <router-link to="/trekker/bookings">My Bookings</router-link>
        <router-link to="/trekker/profile" exact-active-class="active">My Profile</router-link>
      </nav>
      <div class="sidebar-footer">
        <span>Trekker Panel</span>
        <button @click="logout">Logout</button>
      </div>
    </aside>

    <main class="main-content">
      <header class="topbar">
        <h1>Edit Profile</h1>
        <p>Update your personal information.</p>
      </header>

      <section v-if="loading" class="message">Loading profile...</section>

      <section v-else class="profile-card">
        <h2>Personal Information</h2>

        <form @submit.prevent="updateProfile">
          <label>Full Name</label>
          <input v-model="profile.name" type="text" required>

          <label>Email</label>
          <input v-model="profile.email" type="email" required>

          <label>Phone Number</label>
          <input v-model="profile.phone" type="tel">

          <label>Date of Birth</label>
          <input v-model="profile.date_of_birth" type="date">

          <label>Gender</label>
          <select v-model="profile.gender">
            <option value="">Select Gender</option>
            <option value="Male">Male</option>
            <option value="Female">Female</option>
            <option value="Other">Other</option>
            <option value="Prefer not to say">Prefer not to say</option>
          </select>

          <label>Address</label>
          <textarea v-model="profile.address" rows="3"></textarea>

          <label>Emergency Contact Number</label>
          <input v-model="profile.emergency_contact" type="tel">

          <div class="actions">
            <button type="submit" :disabled="saving">
              {{ saving ? 'Saving...' : 'Save Changes' }}
            </button>
            <button type="button" class="cancel" @click="router.push('/trekker/profile')">
              Cancel
            </button>
          </div>
        </form>
      </section>

      <p v-if="success" class="success">{{ success }}</p>
      <p v-if="error" class="error">{{ error }}</p>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '../../services/api'

const router = useRouter()

const profile = ref({
  name: '',
  email: '',
  phone: '',
  date_of_birth: '',
  gender: '',
  address: '',
  emergency_contact: ''
})

const loading = ref(true)
const saving = ref(false)
const success = ref('')
const error = ref('')

async function fetchProfile() {
  try {
    const response = await api.get('/trekker/profile')
    profile.value = {
      name: response.data.name || '',
      email: response.data.email || '',
      phone: response.data.phone || '',
      date_of_birth: response.data.date_of_birth || '',
      gender: response.data.gender || '',
      address: response.data.address || '',
      emergency_contact: response.data.emergency_contact || ''
    }
  } catch (err) {
    error.value = err.response?.data?.error || 'Unable to load profile.'
  } finally {
    loading.value = false
  }
}

async function updateProfile() {
  saving.value = true
  success.value = ''
  error.value = ''

  try {
    await api.put('/trekker/profile', profile.value)
    router.push('/trekker/profile')
  } catch (err) {
    error.value = err.response?.data?.error || 'Profile update failed.'
  } finally {
    saving.value = false
  }
}

async function logout() {
  try {
    await api.post('/auth/logout')
    router.push('/login')
  } catch (err) {
    error.value = 'Unable to logout. Please try again.'
  }
}

onMounted(fetchProfile)
</script>

<style scoped>
.dashboard {
  display: flex;
  min-height: 100vh;
  background: #f4f6f9;
  color: #1e293b;
  font-family: Arial, sans-serif;
}
.sidebar {
  width: 240px;
  background: #172033;
  color: white;
  padding: 25px 18px;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
}
.sidebar h2 { margin-bottom: 35px; font-size: 23px; }
.sidebar nav { display: flex; flex-direction: column; gap: 10px; }
.sidebar nav a {
  color: #cbd5e1;
  text-decoration: none;
  padding: 12px;
  border-radius: 6px;
}
.sidebar nav a:hover, .sidebar nav a.active { background: #334155; color: white; }
.sidebar-footer {
  margin-top: auto;
  color: #94a3b8;
  font-size: 13px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.sidebar-footer button { padding: 10px; cursor: pointer; }
.main-content { flex: 1; padding: 35px; min-width: 0; }
.topbar { margin-bottom: 30px; }
.topbar h1 { margin: 0 0 8px; }
.topbar p { color: #64748b; margin: 0; }
.profile-card {
  background: white;
  padding: 25px;
  border-radius: 10px;
  margin-bottom: 25px;
  max-width: 650px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}
.profile-card h2 { margin-top: 0; font-size: 20px; }
.profile-card form { display: flex; flex-direction: column; gap: 12px; }
.profile-card label { font-size: 14px; font-weight: bold; }
.profile-card input, .profile-card select, .profile-card textarea {
  padding: 12px;
  border: 1px solid #cbd5e1;
  border-radius: 5px;
  margin-bottom: 8px;
  font-family: inherit;
  font-size: 14px;
  background: white;
}
.profile-card textarea { resize: vertical; }
.actions { display: flex; gap: 12px; margin-top: 8px; }
.actions button {
  flex: 1;
  padding: 12px;
  background: #172033;
  color: white;
  border: none;
  border-radius: 5px;
  cursor: pointer;
}
.actions .cancel { background: #64748b; }
.actions button:disabled { opacity: 0.6; cursor: not-allowed; }
.success { color: #15803d; }
.error { color: #dc2626; }
.message { padding: 25px; }
@media (max-width: 600px) {
  .dashboard { flex-direction: column; }
  .sidebar { width: auto; }
  .main-content { padding: 20px; }
}
</style>
