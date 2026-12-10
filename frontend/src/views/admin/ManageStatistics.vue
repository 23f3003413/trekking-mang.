
<template>
  <div class="trek-layout theme-admin">

    <aside class="sidebar">
      <h2>TrekManager</h2>

      <nav>
        <router-link to="/admin">Dashboard</router-link>
        <router-link to="/admin/treks">Manage Treks</router-link>
        <router-link to="/admin/staff">Manage Staff</router-link>
        <router-link to="/admin/users">Manage Users</router-link>
        <router-link to="/admin/bookings">Bookings</router-link>
        <router-link to="/admin/statistics" class="active">Statistics</router-link>
        
      </nav>

      <p class="sidebar-footer">Admin Panel</p>
    </aside>

    <main class="main-content">

      <header class="page-header">
        <h1>Trekking Statistics & Reports</h1>
        <p>Overview of trekking platform activity.</p>
      </header>

      <p v-if="error" class="error-message">{{ error }}</p>

      <div v-if="loading">Loading statistics...</div>

      <div v-else-if="stats">

        <!-- Total Counts -->
        <section class="stats-grid">
          <div class="stat-card">
            <h3>Total Treks</h3>
            <h1>{{ stats.total_treks }}</h1>
          </div>

          <div class="stat-card">
            <h3>Total Trekkers</h3>
            <h1>{{ stats.total_users }}</h1>
          </div>

          <div class="stat-card">
            <h3>Total Staff</h3>
            <h1>{{ stats.total_staff }}</h1>
          </div>

          <div class="stat-card">
            <h3>Total Bookings</h3>
            <h1>{{ stats.total_bookings }}</h1>
          </div>
        </section>

        <!-- Booking Status -->
        <section class="report-card">
          <h2>Booking Status Report</h2>

          <div v-for="(count, status) in stats.booking_status" :key="status"
               class="report-row">
            <span>{{ status }}</span>
            <strong>{{ count }}</strong>
          </div>
        </section>

        <!-- Trek Status -->
        <section class="report-card">
          <h2>Trek Status Report</h2>

          <div v-for="(count, status) in stats.trek_status" :key="status"
               class="report-row">
            <span>{{ status }}</span>
            <strong>{{ count }}</strong>
          </div>
        </section>

      </div>

      <button class="primary-btn" @click="fetchStatistics">
        Refresh Statistics
      </button>

    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../../services/api'

const stats = ref(null)
const loading = ref(false)
const error = ref('')

// Fetch statistics from Flask
async function fetchStatistics() {
  loading.value = true
  error.value = ''

  try {
    const response = await api.get('/admin/statistics')
    stats.value = response.data
  } catch (err) {
    error.value = err.response?.data?.error || 'Unable to load statistics.'
  } finally {
    loading.value = false
  }
}

onMounted(fetchStatistics)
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
  margin-bottom: 8px;
}

.page-header p {
  color: #64748b;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 25px;
}

.stat-card,
.report-card {
  background: white;
  padding: 25px;
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}

.stat-card h3 {
  color: #64748b;
  font-size: 15px;
}

.stat-card h1 {
  color: #2563eb;
  font-size: 30px;
}

.report-card {
  margin-bottom: 25px;
}

.report-row {
  display: flex;
  justify-content: space-between;
  padding: 14px 5px;
  border-bottom: 1px solid #e2e8f0;
}

.primary-btn {
  background: #2563eb;
  color: white;
  border: none;
  padding: 11px 17px;
  border-radius: 6px;
  cursor: pointer;
}

.error-message {
  color: #dc2626;
}

@media (max-width: 900px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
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
  }

  .stats-grid {
    grid-template-columns: 1fr;
  }
}
</style>
