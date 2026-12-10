
<template>
  <div class="trek-layout theme-admin">

    <!-- Sidebar -->
    <aside class="sidebar">
      <h2>TrekManager</h2>

      <nav>
        <router-link to="/admin">Dashboard</router-link>
        <router-link to="/admin/treks">Manage Treks</router-link>
        <router-link to="/admin/staff">Manage Staff</router-link>
        <router-link to="/admin/users" class="active">Manage Users</router-link>
        <router-link to="/admin/bookings"> Bookings</router-link>
        <router-link to="/admin/statistics">Statistics</router-link>
      </nav>

      <p class="sidebar-footer">Admin Panel</p>
    </aside>

    <!-- Main Content -->
    <main class="main-content">

      <header class="page-header">
        <div>
          <h1>Manage Users</h1>
          <p>View and manage registered platform users.</p>
        </div>
      </header>

      <p v-if="error" class="error-message">{{ error }}</p>
      <p v-if="success" class="success-message">{{ success }}</p>

      <!-- Search -->
      <div class="search-box">
        <input
          v-model="searchQuery"
          placeholder="Search user by name or ID..."
        />
        <button class="primary-btn" @click="fetchUsers">Show All</button>
      </div>

      <!-- Users Table -->
      <section class="table-container">
        <div class="table-heading">
          <h2>All Users</h2>
          <span>{{ filteredUsers.length }} users found</span>
        </div>

        <p v-if="loading">Loading users...</p>

        <table v-else-if="filteredUsers.length">
          <thead>
            <tr>
              <th>ID</th>
              <th>Name</th>
              <th>Email</th>
              <th>Role</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>

          <tbody>
            <tr v-for="user in filteredUsers" :key="user.id">
              <td>{{ user.id }}</td>
              <td>{{ user.name }}</td>
              <td>{{ user.email }}</td>
              <td>{{ user.role }}</td>

              <td>
                <span class="status-badge"
                  :class="{ inactive: !user.is_active }">
                  {{ user.is_active ? 'Active' : 'Inactive' }}
                </span>
              </td>

              <td>
                <button
                  v-if="user.role !== 'Admin'"
                  :class="user.is_active ? 'deactivate-btn' : 'activate-btn'"
                  @click="changeStatus(user)"
                >
                  {{ user.is_active ? 'Deactivate' : 'Activate' }}
                </button>

                <span v-else>Protected</span>
              </td>
            </tr>
          </tbody>
        </table>

        <p v-else class="empty-message">No users found.</p>
      </section>

    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../../services/api'

const users = ref([])
const searchQuery = ref('')
const loading = ref(false)
const error = ref('')
const success = ref('')

// Search users by name or ID
const filteredUsers = computed(() => {
  const query = searchQuery.value.trim().toLowerCase()

  if (!query) {
    return users.value
  }

  return users.value.filter(user =>
    user.name.toLowerCase().includes(query) ||
    String(user.id) === query
  )
})

// Fetch all users
async function fetchUsers() {
  loading.value = true
  error.value = ''

  try {
    const response = await api.get('/admin/users')
    users.value = response.data
  } catch (err) {
    error.value = err.response?.data?.error || 'Unable to load users.'
  } finally {
    loading.value = false
  }
}

// Activate or deactivate user
async function changeStatus(user) {
  const action = user.is_active ? 'deactivate' : 'activate'

  if (!window.confirm(`Are you sure you want to ${action} this user?`)) {
    return
  }

  error.value = ''
  success.value = ''

  try {
    await api.patch(`/admin/users/${user.id}/status`, {
      is_active: !user.is_active
    })

    success.value = `User ${action}d successfully.`
    await fetchUsers()
  } catch (err) {
    error.value = err.response?.data?.error || 'Unable to update user status.'
  }
}

onMounted(fetchUsers)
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
  margin-bottom: 25px;
}

.page-header h1 {
  margin: 0 0 8px;
}

.page-header p {
  color: #64748b;
}

.search-box {
  display: flex;
  gap: 10px;
  margin-bottom: 25px;
}

.search-box input {
  flex: 1;
  padding: 12px;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
}

.primary-btn {
  background: #2563eb;
  color: white;
  border: none;
  padding: 11px 17px;
  border-radius: 6px;
  cursor: pointer;
}

.table-container {
  background: white;
  padding: 25px;
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}

.table-heading {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.table-heading h2 {
  margin-top: 0;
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

.deactivate-btn,
.activate-btn {
  border: none;
  padding: 7px 10px;
  border-radius: 5px;
  cursor: pointer;
}

.deactivate-btn {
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

@media (max-width: 600px) {
  .trek-layout {
    flex-direction: column;
  }

  .sidebar {
    width: 100%;
  }

  .main-content {
    padding: 20px;
    overflow-x: auto;
  }
}
</style>
