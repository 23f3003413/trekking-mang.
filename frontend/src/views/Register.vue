
<template>
  <div class="register-page">
    <div class="register-box">
      <h1>TrekManager</h1>
      <h2>Create Trekker Account</h2>
      <p class="subtitle">Register to explore and book treks.</p>

      <form @submit.prevent="register">
        <label>Full Name *</label>
        <input v-model="form.name" type="text" placeholder="Enter full name" required>

        <label>Email *</label>
        <input v-model="form.email" type="email" placeholder="Enter email" required>

        <label>Phone Number</label>
        <input v-model="form.phone" type="tel" placeholder="Enter phone number">

        <label>Date of Birth</label>
        <input v-model="form.date_of_birth" type="date" :max="today">

        <label>Gender</label>
        <select v-model="form.gender">
          <option value="">Select Gender</option>
          <option value="Male">Male</option>
          <option value="Female">Female</option>
          <option value="Other">Other</option>
          <option value="Prefer not to say">Prefer not to say</option>
        </select>

        <label>Address</label>
        <textarea v-model="form.address" rows="3" placeholder="Enter address"></textarea>

        <label>Emergency Contact</label>
        <input v-model="form.emergency_contact" type="tel" placeholder="Emergency contact number">

        <label>Password *</label>
        <input v-model="form.password" type="password" minlength="8" placeholder="Minimum 8 characters" required>

        <label>Confirm Password *</label>
        <input v-model="confirmPassword" type="password" minlength="8" placeholder="Confirm password" required>

        <button type="submit" :disabled="loading">
          {{ loading ? 'Registering...' : 'Create Account' }}
        </button>
      </form>

      <p v-if="success" class="success">{{ success }}</p>
      <p v-if="error" class="error">{{ error }}</p>

      <p class="login-link">
        Already have an account?
        <router-link to="/login">Login here</router-link>
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import api from '../services/api'

const router = useRouter()

const today = computed(() => new Date().toISOString().split('T')[0])

const form = ref({
  name: '',
  email: '',
  phone: '',
  date_of_birth: '',
  gender: '',
  address: '',
  emergency_contact: '',
  password: ''
})

const confirmPassword = ref('')
const loading = ref(false)
const success = ref('')
const error = ref('')

async function register() {
  loading.value = true
  success.value = ''
  error.value = ''

  if (form.value.password !== confirmPassword.value) {
    error.value = 'Passwords do not match.'
    loading.value = false
    return
  }

  try {
    await api.post('/auth/register', form.value)

    success.value = 'Registration successful! Redirecting to login...'

    setTimeout(() => {
      router.push('/login')
    }, 1200)

  } catch (err) {
    error.value = err.response?.data?.error || 'Registration failed.'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.register-page {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: #f4f6f9;
  padding: 30px 15px;
}

.register-box {
  width: 100%;
  max-width: 480px;
  padding: 30px;
  background: white;
  border-radius: 10px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

h1, h2, .subtitle, .login-link {
  text-align: center;
}

h1 {
  color: #172033;
  margin-bottom: 10px;
}

h2 {
  margin-bottom: 8px;
}

.subtitle {
  color: #64748b;
  margin-bottom: 25px;
}

form {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

label {
  font-size: 14px;
  font-weight: bold;
  color: #334155;
}

input, select, textarea {
  width: 100%;
  padding: 12px;
  box-sizing: border-box;
  border: 1px solid #cbd5e1;
  border-radius: 5px;
  font-family: inherit;
}

textarea {
  resize: vertical;
}

button {
  width: 100%;
  padding: 13px;
  margin-top: 12px;
  background: #172033;
  color: white;
  border: none;
  border-radius: 5px;
  cursor: pointer;
}

button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.error {
  color: #dc2626;
  text-align: center;
}

.success {
  color: #15803d;
  text-align: center;
}

.login-link {
  margin-top: 22px;
  color: #64748b;
}

.login-link a {
  color: #172033;
  font-weight: bold;
}
</style>
