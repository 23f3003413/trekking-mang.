
<template>
  <div class="dashboard theme-trekker">
    <aside class="sidebar">
      <h2>TrekManager</h2>

      <nav>
        <router-link to="/trekker" exact-active-class="active">
          Dashboard
        </router-link>
        <router-link to="/trekker/treks">
          Browse Treks
        </router-link>
        <router-link to="/trekker/bookings">
          My Bookings
        </router-link>
        <router-link to="/trekker/profile">
          My Profile
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <span>Trekker Panel</span>
        <button @click="logout">Logout</button>
      </div>
    </aside>

    <main class="main-content">
      <header class="topbar">
        <div>
          <h1>Trekker Dashboard</h1>
          <p>Explore treks and manage your bookings</p>
        </div>
        <span class="role-label">Trekker</span>
      </header>

      <section v-if="loading" class="message">
        Loading dashboard...
      </section>

      <section v-else-if="error" class="error-message">
        {{ error }}
        <button @click="fetchDashboard">Retry</button>
      </section>

      <template v-else>
        <section class="stats-grid">
          <div class="stat-card">
            <span>Total Bookings</span>
            <h2>{{ dashboard.total_bookings }}</h2>
          </div>

          <div class="stat-card">
            <span>Active Bookings</span>
            <h2>{{ dashboard.active_bookings }}</h2>
          </div>

          <div class="stat-card">
            <span>Available Treks</span>
            <h2>{{ dashboard.available_treks }}</h2>
          </div>
        </section>

        <section class="details-section">
          <h2>Recent Bookings</h2>

          <div v-if="dashboard.recent_bookings.length === 0" class="message">
            You have not booked any treks yet.
          </div>

          <div v-else class="booking-grid">
            <div
              v-for="booking in dashboard.recent_bookings"
              :key="booking.id"
              class="booking-card"
            >
              <h3>{{ booking.trek_name }}</h3>

              <p><strong>Location:</strong> {{ booking.location }}</p>
              <p><strong>Start Date:</strong> {{ booking.start_date || 'N/A' }}</p>
              <p><strong>End Date:</strong> {{ booking.end_date || 'N/A' }}</p>

              <div class="booking-status">
                <span>Booking: {{ booking.booking_status }}</span>
                <span>Trek: {{ booking.trek_status }}</span>
                <span>Progress: {{ booking.trek_progress }}</span>
              </div>

              <p><strong>Payment:</strong> {{ booking.payment_status }}</p>
            </div>
          </div>

          <router-link to="/trekker/bookings" class="view-link">
            View All Bookings
          </router-link>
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
  total_bookings: 0,
  active_bookings: 0,
  available_treks: 0,
  recent_bookings: []
})

const loading = ref(true)
const error = ref('')

async function fetchDashboard() {
  loading.value = true
  error.value = ''

  try {
    const response = await api.get('/trekker/dashboard')
    dashboard.value = response.data
  } catch (err) {
    error.value =
      err.response?.data?.error || 'Unable to load dashboard.'
  } finally {
    loading.value = false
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

onMounted(fetchDashboard)
</script>

<style scoped>

.dashboard {
  display: flex;
  min-height: 100vh;
  background: #fff7ed;
  color: #1e293b;
  font-family: Arial, sans-serif;
}

/* Sidebar */
.sidebar {
  width: 240px;
  background: #292018;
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
  color: #fed7aa;
  text-decoration: none;
  padding: 12px;
  border-radius: 6px;
  transition: 0.2s;
}

.sidebar nav a:hover,
.sidebar nav a.active {
  background: #c2410c;
  color: white;
}

.sidebar-footer {
  margin-top: auto;
  color: #fdba74;
  font-size: 13px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.sidebar-footer button {
  background: #9a3412;
  color: white;
  border: none;
  padding: 11px 14px;
  border-radius: 6px;
  cursor: pointer;
  text-align: left;
  font-size: 14px;
  transition: 0.2s;
}

.sidebar-footer button:hover {
  background: #c2410c;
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
  color: #292018;
}

.topbar p {
  color: #78716c;
  margin: 0;
}

.role-label {
  background: #ffedd5;
  color: #c2410c;
  padding: 9px 15px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 600;
}

/* Statistics */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}

.stat-card,
.booking-card {
  background: white;
  padding: 24px;
  border-radius: 10px;
  border-top: 3px solid #f97316;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.stat-card span {
  color: #78716c;
  font-size: 14px;
}

.stat-card h2 {
  font-size: 32px;
  margin: 15px 0 0;
  color: #c2410c;
}

/* Bookings */
.details-section {
  margin-top: 35px;
}

.details-section h2 {
  color: #292018;
}

.booking-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 20px;
}

.booking-card h3 {
  margin-top: 0;
  color: #9a3412;
}

.booking-card p {
  color: #57534e;
  font-size: 14px;
}

.booking-status {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin: 18px 0;
}

.booking-status span {
  background: #ffedd5;
  color: #9a3412;
  padding: 8px;
  border-radius: 5px;
  font-size: 12px;
}

.view-link {
  display: inline-block;
  margin-top: 20px;
  color: #ea580c;
  font-weight: 600;
  text-decoration: none;
}

.view-link:hover {
  color: #9a3412;
  text-decoration: underline;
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
  .booking-grid {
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
    flex-direction: column;
    gap: 15px;
  }

  .stats-grid {
    grid-template-columns: 1fr;
  }
}

</style>

