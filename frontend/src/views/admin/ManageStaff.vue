
<template>
  <div class="trek-layout theme-admin">

    <!-- Sidebar -->
    <aside class="sidebar">
      <h2>TrekManager</h2>

      <nav>
        <router-link to="/admin">Dashboard</router-link>
        <router-link to="/admin/treks">Manage Treks</router-link>
        <router-link to="/admin/staff" class="active">Manage Staff</router-link>
        <router-link to="/admin/users">Manage Users</router-link>
        <router-link to="/admin/bookings">Bookings</router-link>
        <router-link to="/admin/statistics">Statistics</router-link>
      </nav>

      <p class="sidebar-footer">Admin Panel</p>
    </aside>

    <!-- Main Content -->
    <main class="main-content">

      <header class="page-header">
        <div>
          <h1>Manage Staff</h1>
          <p>Add and manage trekking staff members.</p>
        </div>

        <button class="primary-btn" @click="showForm = !showForm">
          + Add New Staff
        </button>
      </header>

      <p v-if="error" class="error-message">{{ error }}</p>
      <p v-if="success" class="success-message">{{ success }}</p>

      <!-- Add Staff Form -->
      <section v-if="showForm" class="form-container">
        <h2>Add New Staff</h2>

        <form @submit.prevent="addStaff">
          <div class="form-grid">
            <div class="form-group">
              <label>Name</label>
              <input v-model.trim="name" required />
            </div>

            <div class="form-group">
              <label>Email</label>
              <input v-model.trim="email" type="email" required />
            </div>

            <div class="form-group">
              <label>Password</label>
              <input v-model="password" type="password" required />
            </div>
          </div>

          <div class="form-actions">
            <button class="primary-btn" type="submit" :disabled="saving">
              Add Staff
            </button>

            <button class="secondary-btn" type="button" @click="showForm = false">
              Cancel
            </button>
          </div>
        </form>
      </section>

      <!-- Edit Staff Profile Form -->
      <section v-if="editingId" class="form-container">
        <h2>Edit Staff Profile</h2>

        <form @submit.prevent="updateStaff">
          <div class="form-grid">

            <div class="form-group">
              <label>Phone</label>
              <input v-model.trim="profileForm.phone" type="tel" />
            </div>

            <div class="form-group">
              <label>Experience (Years)</label>
              <input
                v-model.number="profileForm.experience_years"
                type="number"
                min="0"
                required
              />
            </div>

            <div class="form-group">
              <label>Specialization</label>
              <input v-model.trim="profileForm.specialization" />
            </div>

          </div>

          <div class="form-actions">
            <button class="primary-btn" type="submit" :disabled="saving">
              {{ saving ? 'Saving...' : 'Save Changes' }}
            </button>

            <button class="secondary-btn" type="button" @click="editingId = null">
              Cancel
            </button>
          </div>
        </form>
      </section>

      <!-- Staff Table -->
      <section class="table-container">
        <div class="table-heading">
          <h2>All Trek Staff</h2>
          <span>{{ staffList.length }} staff found</span>
        </div>

        <p v-if="loading">Loading staff...</p>

        <table v-else-if="staffList.length">
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Email</th>
              <th>Phone</th>
              <th>Experience</th>
              <th>Specialization</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>

          <tbody>
            <tr v-for="staff in staffList" :key="staff.id">
              <td>{{ staff.id }}</td>
              <td>{{ staff.name }}</td>
              <td>{{ staff.email }}</td>
              <td>{{ staff.phone || 'Not added' }}</td>
              <td>{{ staff.experience_years }} years</td>
              <td>{{ staff.specialization || 'Not added' }}</td>

              <td>
                <span class="status-badge"
                  :class="{ inactive: !staff.is_active }">
                  {{ staff.is_active ? 'Active' : 'Inactive' }}
                </span>
              </td>

              <td class="actions">
                <button class="edit-btn" @click="editStaff(staff)">
                  Edit
                </button>

                <button
                  :class="staff.is_active ? 'delete-btn' : 'activate-btn'"
                  @click="changeStatus(staff)"
                >
                  {{ staff.is_active ? 'Deactivate' : 'Activate' }}
                </button>
              </td>
            </tr>
          </tbody>
        </table>

        <p v-else class="empty-message">No staff members found.</p>
      </section>

    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../../services/api'

const staffList = ref([])

const name = ref('')
const email = ref('')
const password = ref('')

const showForm = ref(false)
const editingId = ref(null)
const loading = ref(false)
const saving = ref(false)

const error = ref('')
const success = ref('')

const profileForm = ref({
  phone: '',
  experience_years: 0,
  specialization: ''
})

// Fetch all staff
async function fetchStaff() {
  loading.value = true

  try {
    const response = await api.get('/admin/staff')
    staffList.value = response.data
  } catch (err) {
    error.value = err.response?.data?.error || 'Unable to load staff.'
  } finally {
    loading.value = false
  }
}

// Add new staff
async function addStaff() {
  error.value = ''
  success.value = ''
  saving.value = true

  try {
    await api.post('/admin/staff', {
      name: name.value,
      email: email.value,
      password: password.value
    })

    success.value = 'Staff added successfully.'

    name.value = ''
    email.value = ''
    password.value = ''
    showForm.value = false

    await fetchStaff()
  } catch (err) {
    error.value = err.response?.data?.error || 'Unable to add staff.'
  } finally {
    saving.value = false
  }
}

// Open edit form
function editStaff(staff) {
  editingId.value = staff.id

  profileForm.value = {
    phone: staff.phone || '',
    experience_years: staff.experience_years || 0,
    specialization: staff.specialization || ''
  }

  error.value = ''
  success.value = ''
}

// Update staff profile
async function updateStaff() {
  error.value = ''
  success.value = ''
  saving.value = true

  try {
    await api.put(`/admin/staff/${editingId.value}`, {
      phone: profileForm.value.phone || null,
      experience_years: profileForm.value.experience_years,
      specialization: profileForm.value.specialization || null
    })

    success.value = 'Staff profile updated successfully.'
    editingId.value = null

    await fetchStaff()
  } catch (err) {
    error.value = err.response?.data?.error || 'Unable to update staff.'
  } finally {
    saving.value = false
  }
}

// Activate or deactivate staff
async function changeStatus(staff) {
  const action = staff.is_active ? 'deactivate' : 'activate'

  if (!window.confirm(`Are you sure you want to ${action} this staff member?`)) {
    return
  }

  error.value = ''
  success.value = ''

  try {
    await api.patch(`/admin/users/${staff.id}/status`, {
      is_active: !staff.is_active
    })

    success.value = `Staff ${action}d successfully.`
    await fetchStaff()
  } catch (err) {
    error.value = err.response?.data?.error || 'Unable to change staff status.'
  }
}

onMounted(fetchStaff)
</script>

<style scoped>
.trek-layout {
  display: flex;
  min-height: 100vh;
  background: #f4f6f9;
  color: #172033;
  font-family: Arial, sans-serif;
}

.sidebar {
  width: 250px;
  flex-shrink: 0;
  background: #172033;
  color: white;
  padding: 25px 18px;
  display: flex;
  flex-direction: column;
}

.sidebar h2 {
  margin-bottom: 35px;
}

.sidebar nav {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.sidebar nav a {
  color: #cbd5e1;
  text-decoration: none;
  padding: 12px;
  border-radius: 6px;
}

.sidebar nav a:hover,
.sidebar nav a.active {
  background: #334155;
  color: white;
}

.sidebar-footer {
  margin-top: auto;
  color: #94a3b8;
}

.main-content {
  flex: 1;
  min-width: 0;
  padding: 35px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 25px;
  gap: 15px;
}

.page-header h1 {
  margin: 0 0 8px;
}

.page-header p {
  color: #64748b;
}

.primary-btn {
  background: #2563eb;
  color: white;
  border: none;
  padding: 11px 17px;
  border-radius: 6px;
  cursor: pointer;
}

.secondary-btn {
  background: #e2e8f0;
  color: #172033;
  border: none;
  padding: 11px 17px;
  border-radius: 6px;
  cursor: pointer;
}

.form-container,
.table-container {
  background: white;
  padding: 25px;
  border-radius: 10px;
  margin-bottom: 25px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}

.form-container h2,
.table-heading h2 {
  margin-top: 0;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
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
}

.form-group input {
  padding: 11px;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
}

.form-actions {
  display: flex;
  gap: 10px;
  margin-top: 22px;
}

.table-heading {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.table-heading span {
  color: #64748b;
}

table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 20px;
}

th, td {
  padding: 14px 10px;
  border-bottom: 1px solid #e2e8f0;
  text-align: left;
  font-size: 13px;
}

th {
  background: #f8fafc;
}

.status-badge {
  background: #e0e7ff;
  color: #3730a3;
  padding: 5px 9px;
  border-radius: 15px;
}

.status-badge.inactive {
  background: #fee2e2;
  color: #b91c1c;
}

.actions {
  white-space: nowrap;
}

.edit-btn,
.delete-btn,
.activate-btn {
  border: none;
  padding: 7px 10px;
  border-radius: 5px;
  cursor: pointer;
  margin-right: 5px;
}

.edit-btn {
  background: #dbeafe;
  color: #1d4ed8;
}

.delete-btn {
  background: #fee2e2;
  color: #b91c1c;
}

.activate-btn {
  background: #dcfce7;
  color: #15803d;
}

.error-message {
  color: #dc2626;
  margin-bottom: 15px;
}

.success-message {
  color: #15803d;
  margin-bottom: 15px;
}

.empty-message {
  text-align: center;
  padding: 30px;
  color: #64748b;
}

@media (max-width: 900px) {
  .form-grid {
    grid-template-columns: 1fr;
  }

  .main-content {
    padding: 20px;
    overflow-x: auto;
  }
}

@media (max-width: 600px) {
  .trek-layout {
    flex-direction: column;
  }

  .sidebar {
    width: 100%;
  }

  .page-header {
    align-items: flex-start;
    flex-direction: column;
  }
}
</style>
f