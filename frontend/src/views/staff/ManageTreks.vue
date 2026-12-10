
<template>
  <div class="dashboard theme-staff">

    <!-- Sidebar -->
    <aside class="sidebar">
      <h2>TrekManager</h2>

      <nav>
        <router-link to="/staff" exact-active-class="active">
          Dashboard
        </router-link>

        <router-link to="/staff/treks" exact-active-class="active">
          Manage Treks
        </router-link>

        <router-link to="/staff/profile">
        My Profile
        </router-link>
      </nav>



      <div class="sidebar-footer">
        Staff Panel
      </div>
    </aside>

    <!-- Main Content -->
    <main class="main-content">

      <header class="topbar">
        <div>
          <h1>Manage My Treks</h1>
          <p>Manage your assigned trekking operations</p>
        </div>

        <span class="staff-label">Trek Staff</span>
      </header>

      <section v-if="loading" class="message">
        Loading assigned treks...
      </section>

      <section v-else-if="error" class="error-message">
        {{ error }}
        <button @click="loadTreks">Retry</button>
      </section>

      <template v-else>

        <div v-if="message" class="success-message">
          {{ message }}
        </div>

        <div v-if="treks.length === 0" class="message">
          No treks assigned to you yet.
        </div>

        <section v-else class="trek-grid">

          <div
            v-for="trek in treks"
            :key="trek.id"
            class="trek-card"
          >
            <div class="trek-header">
              <div>
                <h2>{{ trek.name }}</h2>
                <p>{{ trek.location }}</p>
              </div>

              <span class="trek-id">Trek #{{ trek.id }}</span>
            </div>

            <div class="trek-details">
              <p><strong>Difficulty:</strong> {{ trek.difficulty }}</p>
              <p><strong>Duration:</strong> {{ trek.duration }} days</p>
              <p><strong>Start Date:</strong> {{ trek.start_date }}</p>
              <p><strong>End Date:</strong> {{ trek.end_date }}</p>
            </div>

            <div class="divider"></div>

            <!-- Available Slots -->
            <div class="form-section">
              <label>Available Slots</label>

              <div class="control-row">
                <input
                  type="number"
                  min="0"
                  v-model.number="trek.available_slots"
                >

                <button
                  @click="updateSlots(trek)"
                  :disabled="saving"
                >
                  Update Slots
                </button>
              </div>
            </div>

            <!-- Trek Status -->
            <div class="form-section">
              <label>Trek Status</label>

              <div class="control-row">
                <select v-model="trek.status">
                  <option value="Pending" disabled>Pending</option>
                  <option value="Approved" disabled>Approved</option>
                  <option value="Open">Open</option>
                  <option value="Closed">Closed</option>
                  <option value="Completed" disabled>Completed</option>
                </select>

                <button
                  @click="updateStatus(trek)"
                  :disabled="saving"
                >
                  Update Status
                </button>
              </div>
            </div>

            <!-- Trek Progress -->
            <div class="form-section">
              <label>Trek Progress</label>

              <div class="control-row">
                <select v-model="trek.progress">
                  <option>Not Started</option>
                  <option>Started</option>
                  <option>Ongoing</option>
                  <option>Completed</option>
                </select>

                <button
                  @click="updateProgress(trek)"
                  :disabled="saving"
                >
                  Update Progress
                </button>
              </div>
            </div>

            <div class="divider"></div>

            <router-link
              class="participant-link"
              :to="`/staff/treks/${trek.id}/participants`"
            >
              View Participants
            </router-link>

          </div>
        </section>

      </template>

      <button class="back-button" @click="$router.push('/staff')">
        Back to Dashboard
      </button>

    </main>
  </div>
</template>

<script>
import api from '../../services/api'

export default {
  data() {
    return {
      treks: [],
      loading: true,
      saving: false,
      error: '',
      message: ''
    }
  },

  async mounted() {
    await this.loadTreks()
  },

  methods: {
    async loadTreks() {
      this.loading = true
      this.error = ''

      try {
        const response = await api.get('/staff/treks')
        this.treks = response.data
      } catch (error) {
        this.error =
          error.response?.data?.error || 'Failed to load treks'
      } finally {
        this.loading = false
      }
    },

    async updateSlots(trek) {
      this.saving = true
      this.message = ''

      try {
        await api.put(`/staff/treks/${trek.id}/slots`, {
          available_slots: trek.available_slots
        })

        this.message = 'Available slots updated successfully'
      } catch (error) {
        this.message =
          error.response?.data?.error || 'Failed to update slots'
      } finally {
        this.saving = false
      }
    },

    async updateStatus(trek) {
      this.saving = true
      this.message = ''

      try {
        await api.put(`/staff/treks/${trek.id}/status`, {
          status: trek.status
        })

        this.message = 'Trek status updated successfully'
      } catch (error) {
        this.message =
          error.response?.data?.error || 'Failed to update status'
      } finally {
        this.saving = false
      }
    },

    async updateProgress(trek) {
      this.saving = true
      this.message = ''

      try {
        await api.put(`/staff/treks/${trek.id}/progress`, {
          progress: trek.progress
        })

        this.message = 'Trek progress updated successfully'
      } catch (error) {
        this.message =
          error.response?.data?.error || 'Failed to update progress'
      } finally {
        this.saving = false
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
.sidebar nav a.active {
  background: #7c3aed;
  color: white;
}

.sidebar-footer {
  margin-top: auto;
  color: #c4b5fd;
  font-size: 13px;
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

/* Trek cards */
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

.trek-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.trek-header h2 {
  margin: 0 0 8px;
  font-size: 21px;
  color: #4c1d95;
}

.trek-header p {
  color: #64748b;
  margin: 0;
}

.trek-id {
  background: #ede9fe;
  color: #6d28d9;
  padding: 7px 10px;
  border-radius: 5px;
  font-size: 12px;
}

.trek-details {
  margin-top: 20px;
}

.trek-details p {
  color: #475569;
  font-size: 14px;
  margin: 12px 0;
}

/* Dividers */
.divider {
  height: 1px;
  background: #ddd6fe;
  margin: 20px 0;
}

/* Forms */
.form-section {
  margin: 20px 0;
}

.form-section label {
  display: block;
  font-weight: bold;
  font-size: 14px;
  margin-bottom: 10px;
  color: #312e45;
}

.control-row {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

input,
select {
  padding: 10px;
  border: 1px solid #c4b5fd;
  border-radius: 5px;
  min-width: 100px;
  background: white;
  color: #1e293b;
}

input:focus,
select:focus {
  outline: none;
  border-color: #7c3aed;
  box-shadow: 0 0 0 3px rgba(124, 58, 237, 0.15);
}

/* Buttons */
.control-row button,
.back-button {
  background: #7c3aed;
  color: white;
  border: none;
  padding: 10px 15px;
  border-radius: 5px;
  cursor: pointer;
  transition: background 0.2s ease;
}

.control-row button:hover,
.back-button:hover {
  background: #6d28d9;
}

button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* Participants link */
.participant-link {
  display: inline-block;
  background: #7c3aed;
  color: white;
  padding: 10px 15px;
  text-decoration: none;
  border-radius: 5px;
  font-size: 14px;
  transition: background 0.2s ease;
}

.participant-link:hover {
  background: #6d28d9;
}

/* Back button */
.back-button {
  margin-top: 25px;
}

/* Messages */
.success-message {
  background: #dcfce7;
  color: #166534;
  padding: 13px;
  border-radius: 6px;
  margin-bottom: 20px;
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

.message {
  padding: 25px;
  background: white;
  border-radius: 8px;
}

/* Responsive layout */
@media (max-width: 1000px) {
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
    flex-direction: column;
    gap: 15px;
  }
}
</style>
