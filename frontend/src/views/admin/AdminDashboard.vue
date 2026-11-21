
<template>
  <div class="dashboard">
    <!-- Sidebar -->
    <aside class="sidebar">
      <h2>TrekManager</h2>

      <nav>
        <router-link class="active" to="/admin">
          Dashboard
        </router-link>

        <router-link to="/admin/treks">
          Manage Treks
        </router-link>

        <router-link to="/admin/staff">Manage Staff</router-link>
        <router-link to="/admin/users">Manage Users</router-link>
        <router-link to="/admin/bookings">Bookings</router-link>
        <router-link to="/admin/statistics">Statistics</router-link>
      </nav>

      <div class="sidebar-footer">
        Admin Panel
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
import api from '../../services/api'

const dashboard = ref({})
const statistics = ref({
  trek_status: {},
  booking_status: {}
})

const loading = ref(true)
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
      err.response?.data?.message ||
      'Unable to load dashboard data. Please try again.'
  } finally {
    loading.value = false
  }
}

onMounted(fetchDashboard)
</script>

<style scoped>

.sidebar nav a {
  display: block;
  color: #cbd5e1;
  text-decoration: none;
  padding: 12px;
  border-radius: 6px;
}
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
  font-size: 13px;
}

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
