
<template>
  <div class="dashboard theme-admin">

    <!-- Sidebar -->
    <aside class="sidebar">
      <h2>TrekManager</h2>

      <nav>
        <router-link to="/admin" exact-active-class="active">
          Dashboard
        </router-link>

        <router-link to="/admin/treks" active-class="active">
          Manage Treks
        </router-link>

        <router-link to="/admin/staff" active-class="active">
          Manage Staff
        </router-link>

        <router-link to="/admin/users" active-class="active">
          Manage Users
        </router-link>

        <router-link to="/admin/bookings" active-class="active">
          Bookings
        </router-link>

        <router-link to="/admin/statistics" active-class="active">
          Statistics
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <span>Admin Panel</span>

        <button
          class="logout-button"
          @click="logout"
          :disabled="loggingOut"
        >
          {{ loggingOut ? 'Logging out...' : 'Logout' }}
        </button>
      </div>
    </aside>

    <!-- Main Content -->
    <main class="main-content">

      <header class="topbar">
        <div>
          <h1>Admin Dashboard</h1>
          <p>Overview of your trekking platform</p>
        </div>

        <span class="admin-label">Administrator</span>
      </header>

      <section v-if="loading" class="message">
        Loading dashboard...
      </section>

      <section v-else-if="error" class="error-message">
        {{ error }}
        <button @click="fetchDashboard">Retry</button>
      </section>

      <template v-else>

        <!-- Statistics Cards -->
        <section class="stats-grid">

          <div class="stat-card">
            <span>Total Treks</span>
            <h2>{{ dashboard.total_treks }}</h2>
          </div>

          <div class="stat-card">
            <span>Total Users</span>
            <h2>{{ dashboard.total_users }}</h2>
          </div>

          <div class="stat-card">
            <span>Total Staff</span>
            <h2>{{ dashboard.total_staff }}</h2>
          </div>

          <div class="stat-card">
            <span>Total Bookings</span>
            <h2>{{ dashboard.total_bookings }}</h2>
          </div>

        </section>

        <!-- Trek Status -->
        <section class="details-section">
          <h2>Trek Status Overview</h2>

          <div class="status-grid">

            <div
              v-for="(count, status) in statistics.trek_status"
              :key="status"
              class="status-card"
            >
              <span>{{ status }}</span>
              <strong>{{ count }}</strong>
            </div>

          </div>
        </section>

        <!-- Booking Status -->
        <section class="details-section">
          <h2>Booking Status Overview</h2>

          <div class="status-grid">

            <div
              v-for="(count, status) in statistics.booking_status"
              :key="status"
              class="status-card"
            >
              <span>{{ status }}</span>
              <strong>{{ count }}</strong>
            </div>

          </div>
        </section>

      </template>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '../../services/api'

const router = useRouter()

const dashboard = ref({})

const statistics = ref({
  trek_status: {},
  booking_status: {}
})

const loading = ref(true)
const loggingOut = ref(false)
const error = ref('')

async function fetchDashboard() {
  loading.value = true
  error.value = ''

  try {
    const [dashboardResponse, statisticsResponse] =
      await Promise.all([
        api.get('/admin/dashboard'),
        api.get('/admin/statistics')
      ])

    dashboard.value = dashboardResponse.data
    statistics.value = statisticsResponse.data

  } catch (err) {
    error.value =
      err.response?.data?.error ||
      err.response?.data?.message ||
      'Unable to load dashboard data. Please try again.'

  } finally {
    loading.value = false
  }
}

async function logout() {
  if (loggingOut.value) return

  loggingOut.value = true
  error.value = ''

  try {
    await api.post('/auth/logout')
    await router.replace('/login')

  } catch (err) {
    console.error(
      'Logout failed:',
      err.response?.data || err.message
    )

    error.value = 'Unable to logout. Please try again.'

  } finally {
    loggingOut.value = false
  }
}

onMounted(fetchDashboard)
</script>

<style scoped>
.dashboard {
  display: flex;
  min-height: 100vh;
  background: #f4f6f9;
  color: #1e293b;
  font-family: Arial, sans-serif;
}

/* Sidebar */
.sidebar {
  width: 240px;
  background: #172033;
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
  display: block;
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

/* Sidebar Footer */
.sidebar-footer {
  margin-top: auto;
  color: #94a3b8;
  font-size: 13px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.logout-button {
  background: #334155;
  color: white;
  border: none;
  padding: 11px 14px;
  border-radius: 6px;
  cursor: pointer;
  text-align: left;
  font-size: 14px;
}

.logout-button:hover {
  background: #475569;
}

.logout-button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* Main Content */
.main-content {
  flex: 1;
  padding: 35px;
  min-width: 0;
}

.topbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.topbar h1 {
  margin: 0 0 8px;
  color: #172033;
}

.topbar p {
  color: #64748b;
  margin: 0;
}

.admin-label {
  background: #dbeafe;
  color: #1d4ed8;
  padding: 9px 15px;
  border-radius: 20px;
  font-size: 13px;
}

/* Statistics */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.stat-card,
.status-card {
  background: white;
  padding: 24px;
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.stat-card span,
.status-card span {
  color: #64748b;
  font-size: 14px;
}

.stat-card h2 {
  font-size: 32px;
  margin: 15px 0 0;
  color: #172033;
}

/* Status Overview */
.details-section {
  margin-top: 35px;
}

.details-section h2 {
  margin-bottom: 18px;
  font-size: 20px;
  color: #172033;
}

.status-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 15px;
}

.status-card strong {
  display: block;
  margin-top: 12px;
  font-size: 25px;
}

/* Messages */
.message {
  padding: 30px;
}

.error-message {
  color: #dc2626;
  padding: 20px;
}

.error-message button {
  margin-left: 12px;
  padding: 8px 14px;
  cursor: pointer;
}

/* Responsive */
@media (max-width: 900px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .status-grid {
    grid-template-columns: repeat(2, 1fr);
  }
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

  .topbar {
    align-items: flex-start;
    gap: 15px;
    flex-direction: column;
  }
}
</style>
