
<template>
  <div class="trek-layout theme-admin">

    <!-- Sidebar -->
    <aside class="sidebar">
      <h2>TrekManager</h2>

      <nav>
        <router-link to="/admin">Dashboard</router-link>
        <router-link to="/admin/treks" class="active">
          Manage Treks
        </router-link>
        <router-link to="/admin/staff">Manage Staff</router-link>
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
          <h1>Manage Treks</h1>
          <p>Create, update and manage trekking routes.</p>
        </div>

        <button class="primary-btn" @click="openCreateForm">
          + Add New Trek
        </button>
      </header>

      <!-- Search -->
      <section class="search-section">
        <input
          v-model="searchQuery"
          type="text"
          placeholder="Search trek by name or ID..."
          @keyup.enter="searchTreks"
        />

        <button @click="searchTreks">Search</button>
        <button class="secondary-btn" @click="fetchTreks">
          Show All
        </button>
      </section>

      <!-- Error / Success Messages -->
      <p v-if="error" class="error-message">{{ error }}</p>
      <p v-if="success" class="success-message">{{ success }}</p>

      <!-- Trek Form -->
      <section v-if="showForm" class="form-container">

        <h2>{{ editingId ? 'Edit Trek' : 'Create New Trek' }}</h2>

        <form @submit.prevent="saveTrek">

          <div class="form-grid">

            <div class="form-group">
              <label>Trek Name</label>
              <input v-model.trim="form.name" required />
            </div>

            <div class="form-group">
              <label>Location</label>
              <input v-model.trim="form.location" required />
            </div>

            <div class="form-group">
              <label>Difficulty</label>
              <select v-model="form.difficulty" required>
                <option value="Easy">Easy</option>
                <option value="Moderate">Moderate</option>
                <option value="Hard">Hard</option>
              </select>
            </div>

            <div class="form-group">
              <label>Duration (Days)</label>
              <input
                v-model.number="form.duration"
                type="number"
                min="1"
                required
              />
            </div>

            <div class="form-group">
              <label>Available Slots</label>
              <input
                v-model.number="form.available_slots"
                type="number"
                min="0"
                required
              />
            </div>

            <div class="form-group">
              <label>Start Date</label>
              <input
                v-model="form.start_date"
                type="date"
                required
              />
            </div>

            <div class="form-group">
              <label>End Date</label>
              <input
                v-model="form.end_date"
                type="date"
                required
              />
            </div>

            <div class="form-group">
              <label>Assign Staff</label>
              <select v-model="form.assigned_staff_id">
                <option value="">Not Assigned</option>

                <option
                  v-for="staff in staffMembers"
                  :key="staff.id"
                  :value="String(staff.id)"
                >
                  {{ staff.name }} (ID: {{ staff.id }})
                </option>
              </select>
            </div>

            <div class="form-group">
              <label>Trek Status</label>
              <select v-model="form.status">
                <option value="Pending">Pending</option>
                <option value="Approved">Approved</option>
                <option value="Open">Open</option>
                <option value="Closed">Closed</option>
                <option value="Completed">Completed</option>
              </select>
            </div>

          </div>

          <div class="form-actions">
            <button
              type="submit"
              class="primary-btn"
              :disabled="saving"
            >
              {{ saving ? 'Saving...' : 'Save Trek' }}
            </button>

            <button
              type="button"
              class="secondary-btn"
              @click="closeForm"
            >
              Cancel
            </button>
          </div>

        </form>
      </section>

      <!-- Trek Table -->
      <section class="table-container">

        <div class="table-heading">
          <h2>All Trekking Routes</h2>
          <span>{{ treks.length }} treks found</span>
        </div>

        <p v-if="loading">Loading treks...</p>

        <table v-else-if="treks.length">
          <thead>
            <tr>
              <th>ID</th>
              <th>Trek Name</th>
              <th>Location</th>
              <th>Difficulty</th>
              <th>Duration</th>
              <th>Slots</th>
              <th>Staff</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>

          <tbody>
            <tr v-for="trek in treks" :key="trek.id">
              <td>{{ trek.id }}</td>
              <td>{{ trek.name }}</td>
              <td>{{ trek.location }}</td>
              <td>{{ trek.difficulty }}</td>
              <td>{{ trek.duration }} days</td>
              <td>{{ trek.available_slots }}</td>
              <td>
                {{ trek.assigned_staff_name || 'Not Assigned' }}
              </td>
              <td>
                <span class="status-badge">
                  {{ trek.status }}
                </span>
              </td>
              <td class="actions">
                <button
                  class="edit-btn"
                  @click="editTrek(trek)"
                >
                  Edit
                </button>

                <button
                  class="delete-btn"
                  @click="deleteTrek(trek.id)"
                >
                  Delete
                </button>
              </td>
            </tr>
          </tbody>
        </table>

        <p v-else class="empty-message">
          No trekking routes found.
        </p>

      </section>

    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../../services/api'

const treks = ref([])
const staffMembers = ref([])

const loading = ref(false)
const saving = ref(false)
const showForm = ref(false)

const editingId = ref(null)
const searchQuery = ref('')

const error = ref('')
const success = ref('')

const emptyForm = () => ({
  name: '',
  location: '',
  difficulty: 'Easy',
  duration: 1,
  available_slots: 0,
  start_date: '',
  end_date: '',
  assigned_staff_id: '',
  status: 'Pending'
})

const form = ref(emptyForm())

// Fetch all treks
async function fetchTreks() {
  loading.value = true
  error.value = ''
  success.value = ''
  searchQuery.value = ''

  try {
    const response = await api.get('/admin/treks')
    treks.value = response.data
  } catch (err) {
    error.value =
      err.response?.data?.error || 'Unable to load treks.'
  } finally {
    loading.value = false
  }
}

// Fetch available staff members
async function fetchStaff() {
  try {
    const response = await api.get('/admin/staff')
    staffMembers.value = response.data.filter(
      staff => staff.is_active
    )
  } catch (err) {
    error.value =
      err.response?.data?.error || 'Unable to load staff.'
  }
}

// Search treks
async function searchTreks() {
  const query = searchQuery.value.trim()

  if (!query) {
    await fetchTreks()
    return
  }

  loading.value = true
  error.value = ''
  success.value = ''

  try {
    const response = await api.get('/admin/search/treks', {
      params: { q: query }
    })

    treks.value = response.data
  } catch (err) {
    error.value =
      err.response?.data?.error || 'Trek search failed.'
  } finally {
    loading.value = false
  }
}

// Open create form
function openCreateForm() {
  editingId.value = null
  form.value = emptyForm()
  error.value = ''
  success.value = ''
  showForm.value = true
}

// Open edit form
function editTrek(trek) {
  editingId.value = trek.id

  form.value = {
    name: trek.name,
    location: trek.location,
    difficulty: trek.difficulty,
    duration: trek.duration,
    available_slots: trek.available_slots,
    start_date: trek.start_date,
    end_date: trek.end_date,
    assigned_staff_id:
      trek.assigned_staff_id == null
        ? ''
        : String(trek.assigned_staff_id),
    status: trek.status
  }

  error.value = ''
  success.value = ''
  showForm.value = true
}

// Close form
function closeForm() {
  showForm.value = false
  editingId.value = null
  form.value = emptyForm()
}

// Create or update trek
async function saveTrek() {
  error.value = ''
  success.value = ''

  if (form.value.end_date < form.value.start_date) {
    error.value = 'End date cannot be before start date.'
    return
  }

  if (
    form.value.status === 'Open' &&
    !form.value.assigned_staff_id
  ) {
    error.value = 'Assign active staff before opening a trek.'
    return
  }

  const payload = {
    ...form.value,
    assigned_staff_id: form.value.assigned_staff_id
      ? Number(form.value.assigned_staff_id)
      : null
  }

  saving.value = true

  try {
    if (editingId.value) {
      await api.put(
        `/admin/treks/${editingId.value}`,
        payload
      )
      success.value = 'Trek updated successfully.'
    } else {
      await api.post('/admin/treks', payload)
      success.value = 'Trek created successfully.'
    }

    showForm.value = false
    editingId.value = null
    form.value = emptyForm()

    await fetchTreks()

    // fetchTreks clears success, so set it again.
    success.value = editingId.value
      ? 'Trek updated successfully.'
      : 'Trek saved successfully.'

  } catch (err) {
    error.value =
      err.response?.data?.error || 'Unable to save trek.'
  } finally {
    saving.value = false
  }
}

// Delete trek
async function deleteTrek(trekId) {
  const confirmed = window.confirm(
    'Are you sure you want to delete this trek?'
  )

  if (!confirmed) return

  error.value = ''
  success.value = ''

  try {
    await api.delete(`/admin/treks/${trekId}`)

    success.value = 'Trek deleted successfully.'
    await fetchTreks()
    success.value = 'Trek deleted successfully.'

  } catch (err) {
    error.value =
      err.response?.data?.error || 'Unable to delete trek.'
  }
}

// Load data when page opens
onMounted(() => {
  fetchTreks()
  fetchStaff()
})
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

.primary-btn,
.search-section button {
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

.search-section {
  display: flex;
  gap: 10px;
  margin-bottom: 25px;
}

.search-section input {
  flex: 1;
  padding: 12px;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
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

.form-group input,
.form-group select {
  padding: 11px;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  background: white;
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
  white-space: nowrap;
}

.actions {
  white-space: nowrap;
}

.edit-btn,
.delete-btn {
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
