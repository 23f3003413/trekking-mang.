
<template>
  <div class="dashboard">
    <aside class="sidebar">
      <h2>TrekManager</h2>

      <nav>
        <router-link to="/trekker">Dashboard</router-link>
        <router-link to="/trekker/treks">Browse Treks</router-link>
        <router-link to="/trekker/bookings" exact-active-class="active">
          My Bookings
        </router-link>
        <router-link to="/trekker/profile">My Profile</router-link>
      </nav>

      <div class="sidebar-footer">
        <span>Trekker Panel</span>
        <button @click="logout">Logout</button>
      </div>
    </aside>

    <main class="main-content">
      <header class="topbar">
        <h1>My Bookings</h1>
        <p>View your trekking bookings and their current status.</p>
      </header>

      <p v-if="error" class="error">{{ error }}</p>
      <p v-if="success" class="success">{{ success }}</p>

      <section v-if="loading" class="message">
        Loading bookings...
      </section>

      <section v-else>
        <div class="history-header">
          <h2>Booking History ({{ bookings.length }})</h2>

          <button
            class="export-btn"
            :disabled="exporting"
            @click="exportBookings"
          >
            {{ exporting ? 'Requesting Export...' : 'Export Booking History (CSV)' }}
          </button>
        </div>

        <div v-if="bookings.length === 0" class="message">
          You have not booked any treks yet.
          <router-link to="/trekker/treks">
            Browse available treks
          </router-link>
        </div>

        <div v-else class="booking-grid">
          <div
            v-for="booking in bookings"
            :key="booking.id"
            class="booking-card"
          >
            <h3>{{ booking.trek_name }}</h3>

            <p><strong>Location:</strong> {{ booking.location }}</p>
            <p><strong>Booking Date:</strong> {{ formatDate(booking.booking_date) }}</p>
            <p><strong>Start Date:</strong> {{ booking.start_date || 'N/A' }}</p>
            <p><strong>End Date:</strong> {{ booking.end_date || 'N/A' }}</p>

            <div class="status-list">
              <span>Booking: {{ booking.booking_status }}</span>
              <span>Payment: {{ booking.payment_status }}</span>
              <span>Trek: {{ booking.trek_status }}</span>
              <span>Progress: {{ booking.trek_progress }}</span>
            </div>

            <button
              v-if="booking.booking_status === 'Booked'"
              class="cancel-btn"
              :disabled="cancellingId === booking.id"
              @click="cancelBooking(booking)"
            >
              {{ cancellingId === booking.id ? 'Cancelling...' : 'Cancel Booking' }}
            </button>
          </div>
        </div>
      </section>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '../../services/api'

const router = useRouter()

const bookings = ref([])
const loading = ref(true)
const error = ref('')
const success = ref('')
const cancellingId = ref(null)
const exporting = ref(false)

async function fetchBookings() {
  loading.value = true
  error.value = ''

  try {
    const response = await api.get('/trekker/bookings')
    bookings.value = response.data
  } catch (err) {
    error.value =
      err.response?.data?.error || 'Unable to load booking history.'
  } finally {
    loading.value = false
  }
}

async function cancelBooking(booking) {
  const confirmed = window.confirm(
    `Are you sure you want to cancel your booking for ${booking.trek_name}?`
  )

  if (!confirmed) return

  cancellingId.value = booking.id
  error.value = ''
  success.value = ''

  try {
    const response = await api.put(
      `/trekker/bookings/${booking.id}/cancel`
    )

    success.value =
      response.data.message || 'Booking cancelled successfully.'

    await fetchBookings()
  } catch (err) {
    error.value =
      err.response?.data?.error || 'Unable to cancel booking.'
  } finally {
    cancellingId.value = null
  }
}

async function exportBookings() {
  exporting.value = true
  error.value = ''
  success.value = ''

  try {
    const response = await api.post('/trekker/bookings/export')

    success.value =
      response.data.message || 'CSV export request submitted.'
  } catch (err) {
    error.value =
      err.response?.data?.error || 'Unable to request CSV export.'
  } finally {
    exporting.value = false
  }
}

function formatDate(date) {
  return date ? new Date(date).toLocaleDateString() : 'N/A'
}

async function logout() {
  try {
    await api.post('/auth/logout')
    router.push('/login')
  } catch (err) {
    error.value = 'Unable to logout. Please try again.'
  }
}

onMounted(fetchBookings)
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
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.sidebar-footer button {
  padding: 10px;
  cursor: pointer;
}

.main-content {
  flex: 1;
  padding: 35px;
  min-width: 0;
}

.topbar {
  margin-bottom: 30px;
}

.topbar h1 {
  margin: 0 0 8px;
}

.topbar p {
  color: #64748b;
  margin: 0;
}

.history-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 15px;
  margin-bottom: 20px;
}

.history-header h2 {
  margin: 0;
}

.export-btn {
  padding: 11px 16px;
  background: #2563eb;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
}

.export-btn:hover {
  background: #1d4ed8;
}

.export-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.booking-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 20px;
}

.booking-card {
  background: white;
  padding: 24px;
  border-radius: 10px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.booking-card h3 {
  margin-top: 0;
}

.booking-card p {
  color: #475569;
  font-size: 14px;
}

.status-list {
  display: flex;
  flex-wrap: wrap;
  gap: 9px;
  margin-top: 18px;
}

.status-list span {
  background: #f1f5f9;
  padding: 9px;
  border-radius: 5px;
  font-size: 13px;
}

.cancel-btn {
  margin-top: 20px;
  padding: 11px 16px;
  background: #dc2626;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
}

.cancel-btn:hover {
  background: #b91c1c;
}

.cancel-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.message {
  padding: 25px;
}

.error {
  color: #dc2626;
  margin-bottom: 20px;
}

.success {
  color: #15803d;
  margin-bottom: 20px;
}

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

  .history-header {
    align-items: flex-start;
    flex-direction: column;
  }
}
</style>
