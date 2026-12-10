
<template>
  <div class="dashboard theme-staff">

    <!-- Sidebar -->
    <aside class="sidebar">
      <h2>TrekManager</h2>

      <nav>
        <router-link
          to="/staff"
          exact-active-class="active"
        >
          Dashboard
        </router-link>

        <router-link
          to="/staff/treks"
          active-class="active"
        >
          Manage Treks
        </router-link>

        <router-link
          to="/staff/profile"
          active-class="active"
        >
          My Profile
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <span>Staff Panel</span>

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

          <div
            v-if="dashboard.treks.length === 0"
            class="message"
          >
            No treks assigned to you yet.
          </div>

          <div v-else class="trek-grid">

            <div
              v-for="trek in dashboard.treks"
              :key="trek.id"
              class="trek-card"
            >

              <h3>{{ trek.name }}</h3>

              <p>
                <strong>Location:</strong>
                {{ trek.location }}
              </p>

              <p>
                <strong>Difficulty:</strong>
                {{ trek.difficulty }}
              </p>

              <p>
                <strong>Duration:</strong>
                {{ trek.duration }} days
              </p>

              <p>
                <strong>Available Slots:</strong>
                {{ trek.available_slots }}
              </p>

              <div class="trek-status">
                <span>Status: {{ trek.status }}</span>
                <span>Progress: {{ trek.progress }}</span>
              </div>

              <div class="trek-actions">

                <router-link to="/staff/treks">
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
import { useRouter } from 'vue-router'
import api from '../../services/api'

const router = useRouter()

const dashboard = ref({
  assigned_treks: 0,
  registered_trekkers: 0,
  treks: []
})

const loading = ref(true)
const loggingOut = ref(false)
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

async function logout() {
  if (loggingOut.value) return

  loggingOut.value = true
  error.value = ''

  try {
    await api.post('/auth/logout')

    // Replace dashboard history so Back cannot reopen it.
    await router.replace('/login')

  } catch (err) {
    console.error(
      'Logout failed:',
      err.response?.data || err.message
    )

    error.value =
      err.response?.data?.error ||
      'Unable to logout. Please try again.'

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
  background: #f5f3ff;
  color: #1e293b;
  font-family: Arial, sans-serif;
}

/* Sidebar */
.sidebar {
  width: 240px;
  background: #24163b;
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
  color: #ddd6fe;
  text-decoration: none;
  padding: 12px;
  border-radius: 6px;
  display: block;
  transition: 0.2s;
}

.sidebar nav a:hover,
.sidebar nav a.active {
  background: #6d28d9;
  color: white;
}

/* Sidebar Footer */
.sidebar-footer {
  margin-top: auto;
  color: #c4b5fd;
  font-size: 13px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.logout-button {
  background: #4c1d95;
  color: white;
  border: none;
  padding: 11px 14px;
  border-radius: 6px;
  cursor: pointer;
  text-align: left;
  font-size: 14px;
  transition: 0.2s;
}

.logout-button:hover {
  background: #6d28d9;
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
  color: #24163b;
}

.topbar p {
  color: #64748b;
  margin: 0;
}

.staff-label {
  background: #ede9fe;
  color: #6d28d9;
  padding: 9px 15px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 600;
}

/* Statistics */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.stat-card {
  background: white;
  padding: 24px;
  border-radius: 10px;
  border-left: 4px solid #7c3aed;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.stat-card span {
  color: #64748b;
  font-size: 14px;
}

.stat-card h2 {
  font-size: 32px;
  margin: 15px 0 0;
  color: #5b21b6;
}

/* Assigned Treks */
.details-section {
  margin-top: 35px;
}

.details-section h2 {
  margin-bottom: 18px;
  font-size: 20px;
  color: #24163b;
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
  border-top: 3px solid #8b5cf6;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.trek-card h3 {
  margin-top: 0;
  color: #4c1d95;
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
  background: #f3e8ff;
  color: #6b21a8;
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
  background: #6d28d9;
  color: white;
  text-decoration: none;
  padding: 9px 12px;
  border-radius: 5px;
  font-size: 13px;
  transition: 0.2s;
}

.trek-actions a:hover {
  background: #4c1d95;
}

/* Messages */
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

/* Responsive */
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
