
<template>
  <div class="dashboard theme-trekker">
    <aside class="sidebar">
      <h2>TrekManager</h2>

      <nav>
        <router-link to="/trekker">Dashboard</router-link>
        <router-link to="/trekker/treks" exact-active-class="active">
          Browse Treks
        </router-link>
        <router-link to="/trekker/bookings">My Bookings</router-link>
        <router-link to="/trekker/profile">My Profile</router-link>
      </nav>

      <div class="sidebar-footer">
        <span>Trekker Panel</span>
        <button @click="logout">Logout</button>
      </div>
    </aside>

    <main class="main-content">
      <header class="topbar">
        <div>
          <h1>Browse Treks</h1>
          <p>Find and book your next trekking adventure</p>
        </div>
      </header>

      <section class="filters">
        <h2>Search and Filter Treks</h2>

        <div class="filter-grid">
          <input
            v-model="filters.search"
            placeholder="Search trek name"
          >

          <select v-model="filters.difficulty">
            <option value="">All Difficulties</option>
            <option value="Easy">Easy</option>
            <option value="Moderate">Moderate</option>
            <option value="Hard">Hard</option>
          </select>

          <input
            v-model="filters.location"
            placeholder="Enter location"
          >

          <input
            v-model="filters.duration"
            type="number"
            min="1"
            placeholder="Duration (days)"
          >
        </div>

        <div class="filter-actions">
          <button @click="fetchTreks">Apply Filters</button>
          <button class="reset-btn" @click="resetFilters">Reset</button>
        </div>
      </section>

      <p v-if="message" class="success">{{ message }}</p>
      <p v-if="error" class="error">{{ error }}</p>

      <section v-if="loading" class="message">
        Loading treks...
      </section>

      <section v-else class="trek-section">
        <h2>Available Treks ({{ treks.length }})</h2>

        <div v-if="treks.length === 0" class="message">
          No available treks found.
        </div>

        <div v-else class="trek-grid">
          <div
            v-for="trek in treks"
            :key="trek.id"
            class="trek-card"
          >
            <h3>{{ trek.name }}</h3>

            <p><strong>Location:</strong> {{ trek.location }}</p>
            <p><strong>Difficulty:</strong> {{ trek.difficulty }}</p>
            <p><strong>Duration:</strong> {{ trek.duration }} days</p>
            <p><strong>Start Date:</strong> {{ trek.start_date || 'N/A' }}</p>
            <p><strong>End Date:</strong> {{ trek.end_date || 'N/A' }}</p>
            <p><strong>Available Slots:</strong> {{ trek.available_slots }}</p>

            <span class="status">{{ trek.status }}</span>

            <button
              class="book-btn"
              :disabled="bookingId === trek.id"
              @click="bookTrek(trek.id)"
            >
              {{ bookingId === trek.id ? 'Booking...' : 'Book Trek' }}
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

const treks = ref([])
const loading = ref(false)
const bookingId = ref(null)
const error = ref('')
const message = ref('')

const filters = ref({
  search: '',
  difficulty: '',
  location: '',
  duration: ''
})

async function fetchTreks() {
  loading.value = true
  error.value = ''
  message.value = ''

  try {
    const params = {}

    Object.keys(filters.value).forEach(key => {
      if (filters.value[key]) {
        params[key] = filters.value[key]
      }
    })

    const response = await api.get('/trekker/treks', { params })
    treks.value = response.data
  } catch (err) {
    error.value = err.response?.data?.error || 'Unable to load treks.'
  } finally {
    loading.value = false
  }
}

function resetFilters() {
  filters.value = {
    search: '',
    difficulty: '',
    location: '',
    duration: ''
  }

  fetchTreks()
}

async function bookTrek(trekId) {
  bookingId.value = trekId
  error.value = ''
  message.value = ''

  try {
    const response = await api.post('/trekker/bookings', {
      trek_id: trekId
    })

    message.value = response.data.message || 'Trek booked successfully!'
    await fetchTreks()
  } catch (err) {
    error.value = err.response?.data?.error || 'Booking failed.'
  } finally {
    bookingId.value = null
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

onMounted(fetchTreks)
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
  transition: background 0.2s ease;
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

/* Filters */
.filters,
.trek-card {
  background: white;
  padding: 24px;
  border-radius: 10px;
  border-top: 3px solid #FB923C;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.filters h2,
.trek-section h2 {
  font-size: 20px;
  margin-top: 0;
  color: #431D0D;
}

.filter-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
}

.filter-grid input,
.filter-grid select {
  width: 100%;
  padding: 12px;
  border: 1px solid #FED7AA;
  border-radius: 5px;
  background: white;
  color: #1e293b;
}

.filter-grid input:focus,
.filter-grid select:focus {
  outline: none;
  border-color: #EA580C;
  box-shadow: 0 0 0 3px rgba(234, 88, 12, 0.15);
}

/* Filter Buttons */
.filter-actions {
  display: flex;
  gap: 10px;
  margin-top: 18px;
}

.filter-actions button,
.book-btn {
  padding: 10px 16px;
  background: #EA580C;
  color: white;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  transition: background 0.2s ease;
}

.filter-actions button:hover,
.book-btn:hover {
  background: #C2410C;
}

.filter-actions .reset-btn {
  background: #9A3412;
}

.filter-actions .reset-btn:hover {
  background: #7C2D12;
}

/* Trek Cards */
.trek-section {
  margin-top: 30px;
}

.trek-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 20px;
}

.trek-card h3 {
  margin-top: 0;
  color: #9A3412;
}

.trek-card p {
  color: #475569;
  font-size: 14px;
}

/* Trek Status */
.status {
  display: inline-block;
  background: #dcfce7;
  color: #15803d;
  padding: 7px 12px;
  border-radius: 5px;
  font-size: 13px;
  margin: 10px 0;
}

/* Booking Button */
.book-btn {
  display: block;
  width: 100%;
  margin-top: 12px;
}

.book-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* Messages */
.message {
  padding: 25px;
  background: white;
  border-radius: 8px;
}

.success {
  color: #15803d;
  margin-top: 18px;
}

.error {
  color: #dc2626;
  margin-top: 18px;
}

/* Responsive */
@media (max-width: 900px) {
  .filter-grid {
    grid-template-columns: repeat(2, 1fr);
  }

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

  .filter-grid {
    grid-template-columns: 1fr;
  }
}
</style>
