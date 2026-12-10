
<template>
  <div class="dashboard theme-trekker">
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
  background: #FFF7ED;
  color: #1e293b;
  font-family: Arial, sans-serif;
}

/* Sidebar */
.sidebar {
  width: 240px;
  background: #431D0D;
  color: white;
  padding: 25px 18px;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
  border-right: 3px solid #EA580C;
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
  color: #FED7AA;
  text-decoration: none;
  padding: 12px;
  border-radius: 6px;
}

.sidebar nav a:hover,
.sidebar nav a.active {
  background: #EA580C;
  color: white;
}

.sidebar-footer {
  margin-top: auto;
  color: #FDBA74;
  font-size: 13px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.sidebar-footer button {
  padding: 10px;
  background: #EA580C;
  color: white;
  border: none;
  border-radius: 5px;
  cursor: pointer;
}

.sidebar-footer button:hover {
  background: #C2410C;
}

/* Main Content */
.main-content {
  flex: 1;
  padding: 35px;
  min-width: 0;
  background: #FFF7ED;
}

.topbar {
  margin-bottom: 30px;
}

.topbar h1 {
  margin: 0 0 8px;
  color: #431D0D;
}

.topbar p {
  color: #64748b;
  margin: 0;
}

/* Profile Cards */
.profile-card {
  background: white;
  padding: 25px;
  border-radius: 10px;
  margin-bottom: 25px;
  max-width: 750px;
  border-top: 3px solid #FB923C;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.profile-card h2 {
  margin-top: 0;
  font-size: 20px;
  color: #431D0D;
}

.card-heading {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 15px;
}

.card-heading button,
.profile-card form button {
  padding: 12px 18px;
  background: #EA580C;
  color: white;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  transition: background 0.2s ease;
}

.card-heading button:hover,
.profile-card form button:hover {
  background: #C2410C;
}

/* Profile Details */
.details-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 22px;
  margin-top: 25px;
}

.details-grid label,
.profile-card label {
  font-size: 14px;
  font-weight: bold;
  color: #9A3412;
}

.details-grid p {
  margin: 8px 0 0;
  overflow-wrap: anywhere;
  color: #334155;
}

.full-width {
  grid-column: 1 / -1;
}

/* Password Form */
.profile-card form {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.profile-card input {
  padding: 12px;
  border: 1px solid #FED7AA;
  border-radius: 5px;
  margin-bottom: 8px;
  background: white;
  color: #1e293b;
}

.profile-card input:focus {
  outline: none;
  border-color: #EA580C;
  box-shadow: 0 0 0 3px rgba(234, 88, 12, 0.15);
}

.profile-card form button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* Messages */
.success {
  color: #15803d;
}

.error {
  color: #dc2626;
}

.message {
  padding: 25px;
  background: white;
  border-radius: 8px;
}

/* Responsive */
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

  .details-grid {
    grid-template-columns: 1fr;
  }

  .full-width {
    grid-column: auto;
  }

  .card-heading {
    align-items: flex-start;
    flex-direction: column;
  }
}
</style>
