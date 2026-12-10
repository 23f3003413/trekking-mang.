
<template>
  <div class="trek-layout theme-admin">

    <aside class="sidebar">
      <h2>TrekManager</h2>

      <nav>
        <router-link to="/admin">Dashboard</router-link>
        <router-link to="/admin/treks">Manage Treks</router-link>
        <router-link to="/admin/staff">Manage Staff</router-link>
        <router-link to="/admin/users">Manage Users</router-link>
        <router-link to="/admin/bookings" class="active"> Bookings</router-link>
        <router-link to="/admin/statistics">Statistics</router-link>
      </nav>

      <p class="sidebar-footer">Admin Panel</p>
    </aside>

    <main class="main-content">

      <header class="page-header">
        <div>
          <h1>Booking Records</h1>
          <p>View all trek bookings and trekking history.</p>
        </div>
      </header>

      <p v-if="error" class="error-message">{{ error }}</p>

      <section class="table-container">
        <div class="table-heading">
          <h2>All Bookings</h2>
          <span>{{ bookings.length }} bookings found</span>
        </div>

        <p v-if="loading">Loading bookings...</p>

        <table v-else-if="bookings.length">
          <thead>
            <tr>
              <th>Booking ID</th>
              <th>Trekker</th>
              <th>Trek Name</th>
              <th>Booking Date</th>
              <th>Booking Status</th>
              <th>Payment Status</th>
            </tr>
          </thead>

          <tbody>
            <tr v-for="booking in bookings" :key="booking.id">
              <td>{{ booking.id }}</td>
              <td>{{ booking.trekker_name }}</td>
              <td>{{ booking.trek_name }}</td>
              <td>{{ formatDate(booking.booking_date) }}</td>
              <td>{{ booking.booking_status }}</td>
              <td>{{ booking.payment_status }}</td>
            </tr>
          </tbody>
        </table>

        <p v-else class="empty-message">No booking records found.</p>
      </section>

    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../../services/api'

const bookings = ref([])
const loading = ref(false)
const error = ref('')

// Fetch all bookings
async function fetchBookings() {
  loading.value = true
  error.value = ''

  try {
    const response = await api.get('/admin/bookings')
    bookings.value = response.data
  } catch (err) {
    error.value = err.response?.data?.error || 'Unable to load bookings.'
  } finally {
    loading.value = false
  }
}

// Format booking date
function formatDate(date) {
  return date ? new Date(date).toLocaleDateString() : 'N/A'
}

onMounted(fetchBookings)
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

.error-message {
  color: #dc2626;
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
