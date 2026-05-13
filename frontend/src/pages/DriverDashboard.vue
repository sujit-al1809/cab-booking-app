<template>
  <section class="grid">
    <article class="panel">
      <div class="row">
        <h2>Driver dashboard</h2>
        <button class="secondary" @click="loadDashboard">Refresh</button>
      </div>
      <p v-if="driver" class="badge">
        {{ driver.name }} · {{ driver.vehicle_type }} · Rating {{ driver.rating }}
      </p>
      <p class="muted">Weekly earnings: ${{ earnings }}</p>
    </article>

    <article class="panel">
      <h2>Assigned rides</h2>
      <div class="list">
        <div v-for="ride in rides" :key="ride.id" class="item">
          <strong>#{{ ride.id }} · {{ ride.status }}</strong>
          <p>{{ ride.pickup }} → {{ ride.dropoff }}</p>
          <div class="actions">
            <button class="secondary" @click="updateRide(ride.id, 'Accepted')">Accept</button>
            <button class="secondary" @click="updateRide(ride.id, 'Rejected')">Reject</button>
            <button class="primary" @click="updateRide(ride.id, 'Completed')">Mark completed</button>
          </div>
        </div>
      </div>
    </article>
  </section>
</template>

<script setup>
import { onMounted, ref, getCurrentInstance } from 'vue'

const api = getCurrentInstance().appContext.config.globalProperties.$api
const driver = ref(null)
const rides = ref([])
const earnings = ref(0)

async function loadDashboard() {
  const response = await api.get('/drivers/dashboard')
  driver.value = response.data.driver || null
  rides.value = response.data.rides || []
  earnings.value = response.data.earnings || 0
}

async function updateRide(rideId, status) {
  await api.put(`/rides/${rideId}/status`, { status })
  await loadDashboard()
}

onMounted(loadDashboard)
</script>
