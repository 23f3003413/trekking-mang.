
<template>
  <div class="dashboard theme-staff">

    <!-- Sidebar -->
    <aside class="sidebar">
      <h2>TrekManager</h2>

      <nav>
        <router-link to="/staff">
          Dashboard
        </router-link>

        <router-link to="/staff/treks">
          Manage Treks
        </router-link>

        <router-link to="/staff/profile">
          My Profile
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
          <h1>Trek Participants</h1>
          <p>View registered trekkers for your assigned trek</p>
        </div>

        <span class="staff-label">Trek Staff</span>
      </header>

      <section v-if="loading" class="message">
        Loading participants...
      </section>

      <section v-else-if="error" class="error-message">
        {{ error }}
        <button @click="loadParticipants">Retry</button>
      </section>

      <template v-else>

        <section class="details-section">
          <div class="section-header">
            <div>
              <h2>{{ trekName }}</h2>
              <p>Registered Participants</p>
            </div>

            <span class="count-label">
              {{ participants.length }} Participants
            </span>
          </div>

          <div v-if="participants.length === 0" class="empty-state">
            <h3>No Participants Yet</h3>
            <p>No trekkers have registered for this trek.</p>
          </div>

          <div v-else class="table-container">
            <table>
              <thead>
                <tr>
                  <th>Booking ID</th>
                  <th>User ID</th>
                  <th>Name</th>
                  <th>Email</th>
                  <th>Booking Date</th>
                </tr>
              </thead>

              <tbody>
                <tr
                  v-for="person in participants"
                  :key="person.booking_id"
                >
                  <td>#{{ person.booking_id }}</td>
                  <td>{{ person.user_id }}</td>
                  <td>{{ person.name }}</td>
                  <td>{{ person.email }}</td>
                  <td>{{ formatDate(person.booking_date) }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

      </template>

      <button
        class="back-button"
        @click="$router.push('/staff/treks')"
      >
        Back to Manage Treks
      </button>

    </main>
  </div>
</template>

<script>
import api from '../../services/api'

export default {
  data() {
    return {
      trekName: '',
      participants: [],
      loading: true,
      error: ''
    }
  },

  async mounted() {
    await this.loadParticipants()
  },

  methods: {
    async loadParticipants() {
      this.loading = true
      this.error = ''

      try {
        const trekId = this.$route.params.id

        const response = await api.get(
          `/staff/treks/${trekId}/participants`
        )

        this.trekName = response.data.trek_name
        this.participants = response.data.participants

      } catch (error) {
        this.error =
          error.response?.data?.error ||
          'Failed to load participants'
      } finally {
        this.loading = false
      }
    },

    formatDate(date) {
      return new Date(date).toLocaleDateString()
    },

    async logout() {
      try {
        await api.post('/auth/logout')
        this.$router.push('/login')
      } catch (error) {
        this.error = 'Logout failed. Please try again.'
      }
    }
  }
}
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
  background: #261638;
  color: white;
  padding: 25px 18px;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
  border-right: 3px solid #7c3aed;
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
  transition: background 0.2s ease;
}

.sidebar nav a:hover,
.sidebar nav a.router-link-active {
  background: #7c3aed;
  color: white;
}

.sidebar-footer {
  margin-top: auto;
  color: #c4b5fd;
  font-size: 13px;
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.sidebar-footer button {
  padding: 10px;
  background: #7c3aed;
  color: white;
  border: none;
  border-radius: 5px;
  cursor: pointer;
}

.sidebar-footer button:hover {
  background: #6d28d9;
}

/* Main content */
.main-content {
  flex: 1;
  padding: 35px;
  min-width: 0;
  background: #f5f3ff;
}

.topbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.topbar h1 {
  margin: 0 0 8px;
  color: #261638;
}

.topbar p {
  color: #64748b;
  margin: 0;
}

/* Staff badge */
.staff-label {
  background: #ede9fe;
  color: #6d28d9;
  padding: 9px 15px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 600;
}

/* Participants section */
.details-section {
  margin-top: 20px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.section-header h2 {
  margin: 0 0 8px;
  color: #4c1d95;
}

.section-header p {
  color: #64748b;
  margin: 0;
}

.count-label {
  background: #ede9fe;
  color: #6d28d9;
  padding: 9px 14px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 600;
}

/* Table */
.table-container {
  background: white;
  border-radius: 10px;
  overflow-x: auto;
  border-top: 3px solid #8b5cf6;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

table {
  width: 100%;
  border-collapse: collapse;
  min-width: 650px;
}

th, td {
  padding: 17px;
  text-align: left;
  border-bottom: 1px solid #e2e8f0;
  font-size: 14px;
}

th {
  background: #ede9fe;
  color: #4c1d95;
}

td {
  color: #334155;
}

tbody tr:hover {
  background: #f5f3ff;
}

/* Empty state */
.empty-state {
  background: white;
  padding: 45px 20px;
  text-align: center;
  border-radius: 10px;
  border-top: 3px solid #8b5cf6;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.empty-state h3 {
  color: #4c1d95;
}

.empty-state p {
  color: #64748b;
}

/* Back button */
.back-button {
  margin-top: 25px;
  background: #7c3aed;
  color: white;
  border: none;
  padding: 11px 17px;
  border-radius: 5px;
  cursor: pointer;
  transition: background 0.2s ease;
}

.back-button:hover {
  background: #6d28d9;
}

/* Messages */
.message {
  padding: 25px;
  background: white;
  border-radius: 8px;
}

.error-message {
  color: #dc2626;
  padding: 20px;
}

.error-message button {
  margin-left: 10px;
  padding: 8px 14px;
  background: #7c3aed;
  color: white;
  border: none;
  border-radius: 5px;
  cursor: pointer;
}

/* Responsive layout */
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
}
</style>
