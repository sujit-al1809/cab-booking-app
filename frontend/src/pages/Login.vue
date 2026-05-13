<template>
  <section class="panel">
    <h2>Login</h2>
    <form class="list" @submit.prevent="submit">
      <label>
        Email
        <input v-model="form.email" type="email" required />
      </label>
      <label>
        Password
        <input v-model="form.password" type="password" required />
      </label>
      <button class="primary" type="submit">Sign in</button>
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
const form = reactive({ email: '', password: '' })

async function submit() {
  try {
    const response = await api.post('/auth/login', form)
    localStorage.setItem('cab_token', response.data.token)
    localStorage.setItem('cab_user', JSON.stringify(response.data.user))
    router.push('/')
  } catch (error) {
    message.value = error.response?.data?.error || error.response?.data?.message || 'Login failed'
  }
}
</script>
