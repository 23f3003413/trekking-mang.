<template>
  <div>
    <h2>Flask API Connection Test</h2>

    <div>
      <input
        v-model="email"
        type="email"
        placeholder="Admin Email"
      />

      <input
        v-model="password"
        type="password"
        placeholder="Admin Password"
      />

      <button @click="loginAndTest">
        Login and Test Dashboard
      </button>
    </div>

    <p v-if="loading">Connecting...</p>
    <p v-if="error" style="color: red">{{ error }}</p>

    <pre v-if="result">{{ JSON.stringify(result, null, 2) }}</pre>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import api from '../services/api'

const email = ref('admin@gmail.com')
const password = ref('admin123')

const result = ref(null)
const error = ref('')
const loading = ref(false)

async function loginAndTest() {
  loading.value = true
  error.value = ''
  result.value = null

  try {
    // Step 1: Login as Admin
    await api.post('/auth/login', {
      email: email.value,
      password: password.value
    })

    // Step 2: Fetch Admin Dashboard
    const response = await api.get('/admin/dashboard')

    result.value = response.data

  } catch (err) {
    error.value =
      err.response?.data?.message || err.message
  } finally {
    loading.value = false
  }
}
</script>