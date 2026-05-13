<template>
  <div class="shell">
    <header class="topbar">
      <div>
        <p class="eyebrow">Cab Booking App</p>
        <h1>Move riders, drivers, and dispatch from one place.</h1>
      </div>
      <nav class="nav">
        <RouterLink to="/">Home</RouterLink>
        <RouterLink to="/rider">Rider</RouterLink>
        <RouterLink to="/surge">Surge Checker</RouterLink>
        <RouterLink to="/driver">Driver</RouterLink>
        <RouterLink to="/admin">Admin</RouterLink>
        <RouterLink v-if="!isAuthed" to="/login">Login</RouterLink>
        <button v-else class="link-button" @click="logout">Logout</button>
      </nav>
    </header>

    <main class="content">
      <RouterView />
    </main>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { RouterLink, RouterView, useRouter } from 'vue-router'

const router = useRouter()
const isAuthed = computed(() => !!localStorage.getItem('cab_token'))

function logout() {
  localStorage.removeItem('cab_token')
  localStorage.removeItem('cab_user')
  router.push('/')
}
</script>
