<template>
  <section class="panel">
    <h2>Create account</h2>
    <form class="list" @submit.prevent="submit">
      <div class="field-grid">
        <label>
          Email
          <input v-model="form.email" type="email" required />
        </label>
        <label>
          Password
          <input v-model="form.password" type="password" required />
        </label>
      </div>
      <div class="field-grid">
        <label>
          Role
          <select v-model="form.role">
            <option>Rider</option>
            <option>Driver</option>
            <option>Admin</option>
          </select>
        </label>
        <label>
          Name
          <input v-model="form.name" />
        </label>
      </div>
      <div v-if="form.role === 'Driver'" class="field-grid">
        <label>
          Vehicle type
          <input v-model="form.vehicle_type" placeholder="Sedan, Bike, SUV" />
        </label>
        <label>
          Rating
          <input v-model="form.rating" type="number" step="0.1" min="0" max="5" />
        </label>
      </div>
      <button class="primary" type="submit">Register</button>
      <p v-if="message" class="muted">{{ message }}</p>
    </form>
  </section>
</template>

<script setup>
import { reactive, ref, getCurrentInstance } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const api = getCurrentInstance().appContext.config.globalProperties.$api
const message = ref('')
const form = reactive({
  email: '',
  password: '',
  role: 'Rider',
  name: '',
  vehicle_type: 'Sedan',
  rating: 5,
})

async function submit() {
  try {
    await api.post('/auth/register', form)
    message.value = 'Registered successfully. Please log in.'
    router.push('/login')
  } catch (error) {
    message.value = error.response?.data?.error || error.response?.data?.message || 'Registration failed'
  }
}
</script>
