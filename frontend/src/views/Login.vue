
<template>
  <div class="login-page">
    <div class="login-box">
      <h1>TrekManager</h1>
      <h2>Login</h2>

      <form @submit.prevent="login">
        <input
          v-model="email"
          type="email"
          placeholder="Email"
          required
        >

        <input
          v-model="password"
          type="password"
          placeholder="Password"
          required
        >

        <button type="submit" :disabled="loading">
          {{ loading ? 'Logging in...' : 'Login' }}
        </button>
      </form>

      <p v-if="error" class="error">{{ error }}</p>

      <p class="register-link">
        Don't have an account?
        <router-link to="/register">Register here</router-link>
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../services/api'

const router = useRouter()

const email = ref('')
const password = ref('')
const loading = ref(false)
const error = ref('')

async function login() {
  loading.value = true
  error.value = ''

  try {
    const response = await api.post('/auth/login', {
      email: email.value,
      password: password.value
    })

    const role = response.data.user.role

    if (role === 'Admin') {
      router.push('/admin')
    } else if (role === 'Trek Staff') {
      router.push('/staff')
    } else {
      router.push('/trekker')
    }

  } catch (err) {
    error.value = err.response?.data?.error || 'Login failed'
  } finally {
    loading.value = false
  }
}
</script>


<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 25px 15px;
  box-sizing: border-box;

  background:
    linear-gradient(rgba(10, 15, 25, 0.48), rgba(10, 15, 25, 0.65)),
    url('../assets/login.jpg');

  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
}

.login-box {
  width: 100%;
  max-width: 350px;
  padding: 35px;
  box-sizing: border-box;
  background: rgba(255, 255, 255, 0.96);
  border-radius: 14px;
  text-align: center;
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.25);
}

.login-box h1 {
  color: #431D0D;
  margin-bottom: 10px;
  font-size: 28px;
}

.login-box h2 {
  color: #9A3412;
  margin-bottom: 25px;
}

form {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

input {
  width: 100%;
  padding: 13px;
  margin: 0;
  box-sizing: border-box;
  border: 1px solid #FED7AA;
  border-radius: 6px;
  outline: none;
  font-size: 14px;
}

input:focus {
  border-color: #EA580C;
  box-shadow: 0 0 0 3px rgba(234, 88, 12, 0.12);
}

button {
  width: 100%;
  padding: 13px;
  margin-top: 8px;
  cursor: pointer;
  background: #EA580C;
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 15px;
  font-weight: bold;
}

button:hover:not(:disabled) {
  background: #C2410C;
}

button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.error {
  color: #DC2626;
  font-size: 14px;
}

.register-link {
  margin-top: 20px;
  color: #64748B;
  font-size: 14px;
}

.register-link a {
  color: #EA580C;
  font-weight: bold;
  text-decoration: none;
}

.register-link a:hover {
  text-decoration: underline;
}

@media (max-width: 480px) {
  .login-box {
    padding: 25px 20px;
  }
}
</style>
