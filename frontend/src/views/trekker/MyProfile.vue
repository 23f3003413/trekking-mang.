
<template>
  <div class="dashboard theme-trekker">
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
        <h1>My Profile</h1>
        <p>View your personal and account information.</p>
      </header>

      <section v-if="loading" class="message">Loading profile...</section>

      <template v-else>
        <section class="profile-card">
          <div class="card-heading">
            <h2>Personal Information</h2>
            <button @click="router.push('/trekker/profile/edit')">Edit Profile</button>
          </div>

          <div class="details-grid">
            <div><label>Full Name</label><p>{{ profile.name || 'Not provided' }}</p></div>
            <div><label>Email</label><p>{{ profile.email || 'Not provided' }}</p></div>
            <div><label>Phone Number</label><p>{{ profile.phone || 'Not provided' }}</p></div>
            <div><label>Date of Birth</label><p>{{ profile.date_of_birth || 'Not provided' }}</p></div>
            <div><label>Gender</label><p>{{ profile.gender || 'Not provided' }}</p></div>
            <div><label>Emergency Contact</label><p>{{ profile.emergency_contact || 'Not provided' }}</p></div>
            <div class="full-width"><label>Address</label><p>{{ profile.address || 'Not provided' }}</p></div>
          </div>
        </section>

        <section class="profile-card">
          <h2>Change Password</h2>
          <form @submit.prevent="changePassword">
            <label>Current Password</label>
            <input v-model="passwords.current_password" type="password" required>

            <label>New Password</label>
            <input v-model="passwords.new_password" type="password" minlength="8" required>

            <button type="submit" :disabled="savingPassword">
              {{ savingPassword ? 'Updating...' : 'Change Password' }}
            </button>
          </form>
        </section>
      </template>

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

const profile = ref({})
const passwords = ref({
  current_password: '',
  new_password: ''
})

const loading = ref(true)
const savingPassword = ref(false)
const success = ref('')
const error = ref('')

async function fetchProfile() {
  try {
    const response = await api.get('/trekker/profile')
    profile.value = response.data
  } catch (err) {
    error.value = err.response?.data?.error || 'Unable to load profile.'
  } finally {
    loading.value = false
  }
}

async function changePassword() {
  savingPassword.value = true
  success.value = ''
  error.value = ''

  try {
    await api.put('/trekker/profile', {
      current_password: passwords.value.current_password,
      new_password: passwords.value.new_password
    })

    passwords.value.current_password = ''
    passwords.value.new_password = ''
    success.value = 'Password changed successfully!'
  } catch (err) {
    error.value = err.response?.data?.error || 'Password update failed.'
  } finally {
    savingPassword.value = false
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
  background: #FFF7ED;
  color: #431D0D;
  font-family: Arial, sans-serif;
}

.sidebar {
  width: 240px;
  background: #431D0D;
  color: white;
  padding: 25px 18px;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
}

.sidebar h2 {
  margin-bottom: 35px;
  font-size: 23px;
}

.sidebar nav {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.sidebar nav a {
  color: #FED7AA;
  text-decoration: none;
  padding: 12px;
  border-radius: 6px;
  transition: background 0.2s;
}

.sidebar nav a:hover,
.sidebar nav a.active {
  background: #EA580C;
  color: white;
}

.sidebar-footer {
  margin-top: auto;
  color: #FDBA74;
  font-size: 13px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.sidebar-footer button {
  padding: 10px;
  cursor: pointer;
  background: #EA580C;
  color: white;
  border: none;
  border-radius: 5px;
}

.sidebar-footer button:hover {
  background: #C2410C;
}

.main-content {
  flex: 1;
  padding: 35px;
  min-width: 0;
}

.topbar {
  margin-bottom: 30px;
}

.topbar h1 {
  margin: 0 0 8px;
  color: #431D0D;
}

.topbar p {
  color: #9A3412;
  margin: 0;
}

.profile-card {
  background: white;
  padding: 25px;
  border-radius: 10px;
  margin-bottom: 25px;
  max-width: 750px;
  border-top: 4px solid #FB923C;
  box-shadow: 0 2px 8px rgba(67, 29, 13, 0.07);
}

.profile-card h2 {
  margin-top: 0;
  font-size: 20px;
  color: #7C2D12;
}

.card-heading {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 15px;
}

.card-heading button,
.profile-card form button {
  padding: 12px 18px;
  background: #EA580C;
  color: white;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  transition: background 0.2s;
}

.card-heading button:hover,
.profile-card form button:hover:not(:disabled) {
  background: #C2410C;
}

.details-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 22px;
  margin-top: 25px;
}

.details-grid label,
.profile-card label {
  font-size: 14px;
  font-weight: bold;
  color: #9A3412;
}

.details-grid p {
  margin: 8px 0 0;
  color: #431D0D;
  overflow-wrap: anywhere;
}

.full-width {
  grid-column: 1 / -1;
}

.profile-card form {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.profile-card input {
  padding: 12px;
  border: 1px solid #FED7AA;
  border-radius: 5px;
  margin-bottom: 8px;
  outline: none;
}

.profile-card input:focus {
  border-color: #EA580C;
  box-shadow: 0 0 0 3px rgba(234, 88, 12, 0.12);
}

.profile-card form button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.success {
  color: #15803D;
}

.error {
  color: #DC2626;
}

.message {
  padding: 25px;
  color: #9A3412;
}

@media (max-width: 600px) {
  .dashboard {
    flex-direction: column;
  }

  .sidebar {
    width: auto;
  }

  .main-content {
    padding: 20px;
  }

  .details-grid {
    grid-template-columns: 1fr;
  }

  .full-width {
    grid-column: auto;
  }

  .card-heading {
    align-items: flex-start;
    flex-direction: column;
  }
}
</style>
