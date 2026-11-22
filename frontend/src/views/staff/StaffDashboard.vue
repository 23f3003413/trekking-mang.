
<template>
  <div class="dashboard">

    <!-- Sidebar -->
    <aside class="sidebar">
      <h2>TrekManager</h2>

      <nav>
        <router-link to="/staff" exact-active-class="active">
          Dashboard
        </router-link>

        <router-link to="/staff/treks">
          Manage Treks
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <span>Staff Panel</span>
        <button @click="logout">Logout</button>
      </div>
    </aside>

    <!-- Main Content -->
    <main class="main-content">

      <header class="topbar">
        <div>
          <h1>Staff Dashboard</h1>
          <p>Manage your assigned trekking operations</p>
        </div>

        <span class="staff-label">Trek Staff</span>
      </header>

      <section v-if="loading" class="message">
        Loading dashboard...
      </section>

      <section v-else-if="error" class="error-message">
        {{ error }}
        <button @click="fetchDashboard">Retry</button>
      </section>

      <template v-else>

        <!-- Statistics -->
        <section class="stats-grid">
          <div class="stat-card">
            <span>Assigned Treks</span>
            <h2>{{ dashboard.assigned_treks }}</h2>
          </div>

          <div class="stat-card">
            <span>Registered Trekkers</span>
            <h2>{{ dashboard.registered_trekkers }}</h2>
          </div>
        </section>

        <!-- Assigned Treks -->
        <section class="details-section">
          <h2>My Assigned Treks</h2>

          <div v-if="dashboard.treks.length === 0" class="message">
            No treks assigned to you yet.
          </div>

          <div v-else class="trek-grid">
            <div
              v-for="trek in dashboard.treks"
              :key="trek.id"
              class="trek-card"
            >
              <h3>{{ trek.name }}</h3>

              <p><strong>Location:</strong> {{ trek.location }}</p>
              <p><strong>Difficulty:</strong> {{ trek.difficulty }}</p>
              <p><strong>Duration:</strong> {{ trek.duration }} days</p>
              <p><strong>Available Slots:</strong> {{ trek.available_slots }}</p>

              <div class="trek-status">
                <span>Status: {{ trek.status }}</span>
                <span>Progress: {{ trek.progress }}</span>
              </div>

              <div class="trek-actions">
                <router-link :to="`/staff/treks`">
                  Manage Trek
                </router-link>

                <router-link
                  :to="`/staff/treks/${trek.id}/participants`"
                >
                  View Participants
                </router-link>
              </div>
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

const dashboard = ref({
  assigned_treks: 0,
  registered_trekkers: 0,
  treks: []
})

const loading = ref(true)
const error = ref('')

async function fetchDashboard() {
  loading.value = true
  error.value = ''

  try {
    const response = await api.get('/staff/dashboard')
    dashboard.value = response.data
  } catch (err) {
    error.value =
      err.response?.data?.error ||
      'Unable to load dashboard data.'
  } finally {
    loading.value = false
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

.staff-label {
  background: #dbeafe;
  color: #1d4ed8;
  padding: 9px 15px;
  border-radius: 20px;
  font-size: 13px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.stat-card {
  background: white;
  padding: 24px;
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.stat-card span {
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
}

.trek-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 20px;
}

.trek-card {
  background: white;
  padding: 24px;
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.trek-card h3 {
  margin-top: 0;
}

.trek-card p {
  color: #475569;
  font-size: 14px;
}

.trek-status {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin: 18px 0;
  font-size: 13px;
}

.trek-status span {
  background: #f1f5f9;
  padding: 8px;
  border-radius: 5px;
}

.trek-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 18px;
}

.trek-actions a {
  background: #172033;
  color: white;
  text-decoration: none;
  padding: 9px 12px;
  border-radius: 5px;
  font-size: 13px;
}

.message {
  padding: 25px;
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
  .trek-grid {
    grid-template-columns: 1fr;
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

  .stats-grid {
    grid-template-columns: 1fr;
  }
}
</style>
