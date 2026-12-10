
<template>
  <div class="profile-layout theme-staff">
    <aside class="sidebar">
      <h2>TrekManager</h2>

      <nav>
        <router-link to="/staff">Dashboard</router-link>
        <router-link to="/staff/treks">Manage Treks</router-link>
        <router-link to="/staff/profile" class="active">My Profile</router-link>
      </nav>

      <div class="sidebar-footer">
        <span>Staff Panel</span>
        <button @click="logout">Logout</button>
      </div>
    </aside>

    <main class="main-content">
      <header class="page-header">
        <div>
          <h1>My Profile</h1>
          <p>View and update your staff details.</p>
        </div>
        <span class="staff-label">Trek Staff</span>
      </header>

      <p v-if="error" class="error-message">{{ error }}</p>
      <p v-if="success" class="success-message">{{ success }}</p>

      <section v-if="loading" class="form-container">
        Loading profile...
      </section>

      <template v-else>
        <section class="form-container">
          <h2>Personal Information</h2>

          <form @submit.prevent="updateProfile">
            <div class="form-grid">
              <div class="form-group">
                <label>Full Name</label>
                <input :value="profile.name" disabled />
                <small>Name can only be changed by Admin.</small>
              </div>

              <div class="form-group">
                <label>Email Address</label>
                <input :value="profile.email" disabled />
                <small>Email can only be changed by Admin.</small>
              </div>

              <div class="form-group">
                <label>Phone Number</label>
                <input v-model.trim="profile.phone" type="tel" />
              </div>

              <div class="form-group">
                <label>Date of Birth</label>
                <input
                  v-model="profile.date_of_birth"
                  type="date"
                  :max="today"
                />
              </div>

              <div class="form-group">
                <label>Age</label>
                <input :value="calculatedAge" disabled />
                <small>Automatically calculated from DOB.</small>
              </div>

              <div class="form-group">
                <label>Experience (Years)</label>
                <input
                  v-model.number="profile.experience_years"
                  type="number"
                  min="0"
                  required
                />
              </div>

              <div class="form-group full-width">
                <label>Specialization</label>
                <input
                  v-model.trim="profile.specialization"
                  placeholder="e.g. Mountain Trekking"
                />
              </div>
            </div>

            <div class="form-actions">
              <button class="primary-btn" type="submit" :disabled="saving">
                {{ saving ? 'Saving...' : 'Save Profile' }}
              </button>
            </div>
          </form>
        </section>

        <section class="form-container">
          <h2>Change Password</h2>
          <p class="section-description">
            Enter your current password to set a new password.
          </p>

          <form @submit.prevent="changePassword">
            <div class="form-grid">
              <div class="form-group">
                <label>Current Password</label>
                <input
                  v-model="passwordForm.current_password"
                  type="password"
                  autocomplete="current-password"
                  required
                />
              </div>

              <div class="form-group">
                <label>New Password</label>
                <input
                  v-model="passwordForm.new_password"
                  type="password"
                  autocomplete="new-password"
                  minlength="8"
                  required
                />
              </div>

              <div class="form-group">
                <label>Confirm New Password</label>
                <input
                  v-model="passwordForm.confirm_password"
                  type="password"
                  autocomplete="new-password"
                  required
                />
              </div>
            </div>

            <div class="form-actions">
              <button
                class="primary-btn"
                type="submit"
                :disabled="savingPassword"
              >
                {{ savingPassword ? 'Updating...' : 'Change Password' }}
              </button>
            </div>
          </form>
        </section>
      </template>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '../../services/api'

const router = useRouter()

const loading = ref(true)
const saving = ref(false)
const savingPassword = ref(false)

const error = ref('')
const success = ref('')

const profile = ref({
  name: '',
  email: '',
  phone: '',
  date_of_birth: '',
  experience_years: 0,
  specialization: ''
})

const passwordForm = ref({
  current_password: '',
  new_password: '',
  confirm_password: ''
})

const today = new Date().toLocaleDateString('en-CA')

const calculatedAge = computed(() => {
  if (!profile.value.date_of_birth) return ''

  const dob = new Date(`${profile.value.date_of_birth}T00:00:00`)
  const now = new Date()

  let age = now.getFullYear() - dob.getFullYear()

  const birthdayNotReached =
    now.getMonth() < dob.getMonth() ||
    (
      now.getMonth() === dob.getMonth() &&
      now.getDate() < dob.getDate()
    )

  if (birthdayNotReached) age--

  return age >= 0 ? age : ''
})

async function fetchProfile() {
  loading.value = true
  error.value = ''

  try {
    const response = await api.get('/staff/profile')

    profile.value = {
      ...profile.value,
      ...response.data,
      phone: response.data.phone || '',
      date_of_birth: response.data.date_of_birth || '',
      specialization: response.data.specialization || ''
    }
  } catch (err) {
    error.value =
      err.response?.data?.error || 'Unable to load staff profile.'
  } finally {
    loading.value = false
  }
}

async function updateProfile() {
  error.value = ''
  success.value = ''

  if (
    !Number.isInteger(profile.value.experience_years) ||
    profile.value.experience_years < 0
  ) {
    error.value = 'Experience must be a non-negative whole number.'
    return
  }

  if (profile.value.date_of_birth > today) {
    error.value = 'Date of birth cannot be in the future.'
    return
  }

  const payload = {
    phone: profile.value.phone || null,
    date_of_birth: profile.value.date_of_birth || null,
    experience_years: profile.value.experience_years,
    specialization: profile.value.specialization || null
  }

  saving.value = true

  try {
    const response = await api.put('/staff/profile', payload)

    profile.value = {
      ...profile.value,
      ...response.data.user,
      phone: response.data.user.phone || '',
      date_of_birth: response.data.user.date_of_birth || '',
      specialization: response.data.user.specialization || ''
    }

    success.value = 'Profile updated successfully.'
  } catch (err) {
    error.value =
      err.response?.data?.error || 'Unable to update profile.'
  } finally {
    saving.value = false
  }
}

async function changePassword() {
  error.value = ''
  success.value = ''

  if (
    passwordForm.value.new_password !==
    passwordForm.value.confirm_password
  ) {
    error.value = 'New password and confirmation do not match.'
    return
  }

  savingPassword.value = true

  try {
    await api.put('/staff/profile', {
      current_password: passwordForm.value.current_password,
      new_password: passwordForm.value.new_password
    })

    passwordForm.value = {
      current_password: '',
      new_password: '',
      confirm_password: ''
    }

    success.value = 'Password changed successfully.'
  } catch (err) {
    error.value =
      err.response?.data?.error || 'Unable to change password.'
  } finally {
    savingPassword.value = false
  }
}

async function logout() {
  try {
    await api.post('/logout')
  } catch (err) {
    console.error('Logout request failed:', err)
  } finally {
    router.replace('/login')
  }
}

onMounted(fetchProfile)
</script>


<style scoped>
/* Main layout */
.profile-layout {
  display: flex;
  min-height: 100vh;
  background: #f5f3ff;
  color: #172033;
  font-family: Arial, sans-serif;
}

/* Sidebar */
.sidebar {
  width: 240px;
  flex-shrink: 0;
  background: #261638;
  color: white;
  padding: 25px 18px;
  display: flex;
  flex-direction: column;
  border-right: 3px solid #7c3aed;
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
  color: #ddd6fe;
  text-decoration: none;
  padding: 12px;
  border-radius: 6px;
  transition: background 0.2s ease;
}

.sidebar nav a:hover,
.sidebar nav a.active {
  background: #7c3aed;
  color: white;
}

.sidebar-footer {
  margin-top: auto;
  color: #c4b5fd;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.sidebar-footer button {
  background: #7c3aed;
  color: white;
  border: none;
  padding: 10px;
  border-radius: 6px;
  cursor: pointer;
  transition: background 0.2s ease;
}

.sidebar-footer button:hover {
  background: #6d28d9;
}

/* Main content */
.main-content {
  flex: 1;
  min-width: 0;
  padding: 35px;
  background: #f5f3ff;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 25px;
}

.page-header h1 {
  margin: 0 0 8px;
  color: #261638;
}

.page-header p,
.section-description {
  color: #64748b;
}

/* Staff badge */
.staff-label {
  background: #ede9fe;
  color: #6d28d9;
  padding: 9px 15px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 600;
}

/* Profile and password cards */
.form-container {
  background: white;
  padding: 25px;
  border-radius: 10px;
  margin-bottom: 25px;
  border-top: 3px solid #8b5cf6;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.form-container h2 {
  margin-top: 0;
  margin-bottom: 22px;
  color: #261638;
}

/* Form layout */
.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.form-group label {
  font-weight: 600;
  font-size: 14px;
  color: #312e45;
}

.form-group input {
  padding: 11px;
  border: 1px solid #c4b5fd;
  border-radius: 6px;
  min-width: 0;
  background: white;
  color: #1e293b;
}

.form-group input:focus {
  outline: none;
  border-color: #7c3aed;
  box-shadow: 0 0 0 3px rgba(124, 58, 237, 0.15);
}

.form-group input:disabled {
  background: #f1eff8;
  color: #64748b;
  cursor: not-allowed;
}

.form-group small {
  color: #64748b;
  font-size: 12px;
}

.full-width {
  grid-column: 1 / -1;
}

/* Form buttons */
.form-actions {
  display: flex;
  gap: 10px;
  margin-top: 22px;
}

.primary-btn {
  background: #7c3aed;
  color: white;
  border: none;
  padding: 11px 17px;
  border-radius: 6px;
  cursor: pointer;
  transition: background 0.2s ease;
}

.primary-btn:hover {
  background: #6d28d9;
}

.primary-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* Messages */
.error-message {
  color: #dc2626;
  margin-bottom: 15px;
}

.success-message {
  color: #15803d;
  margin-bottom: 15px;
}

/* Responsive layout */
@media (max-width: 900px) {
  .form-grid {
    grid-template-columns: 1fr;
  }

  .main-content {
    padding: 20px;
  }
}

@media (max-width: 600px) {
  .profile-layout {
    flex-direction: column;
  }

  .sidebar {
    width: auto;
  }

  .page-header {
    align-items: flex-start;
    flex-direction: column;
    gap: 15px;
  }
}
</style>
