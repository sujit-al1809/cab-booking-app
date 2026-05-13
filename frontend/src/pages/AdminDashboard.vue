<template>
  <section class="grid">
    <article class="panel">
      <h2>Admin dashboard</h2>
      <p class="muted">Review ride operations, driver availability, and payout reports.</p>
      <button class="primary" @click="loadAll">Refresh data</button>
    </article>

    <article class="panel">
      <h2>All rides</h2>
      <div class="list">
        <div v-for="ride in rides" :key="ride.id" class="item">
          <strong>#{{ ride.id }} · {{ ride.status }}</strong>
          <p>{{ ride.pickup }} → {{ ride.dropoff }}</p>
          <p class="muted">Driver: {{ ride.driver_name || 'Unassigned' }} · Fare ${{ ride.fare }}</p>
        </div>
      </div>
    </article>

    <article class="panel">
      <h2>Drivers</h2>
      <div class="list">
        <div v-for="driver in drivers" :key="driver.id" class="item">
          <strong>{{ driver.name }}</strong>
          <p class="muted">{{ driver.vehicle_type }} · {{ driver.is_available ? 'Available' : 'Busy' }}</p>
        </div>
      </div>
    </article>
  </section>
</template>

<script setup>
import { onMounted, ref, getCurrentInstance } from 'vue'

const api = getCurrentInstance().appContext.config.globalProperties.$api
const rides = ref([])
const drivers = ref([])

async function loadAll() {
  const [ridesResponse, driversResponse] = await Promise.all([
    api.get('/rides/history'),
    api.get('/drivers/available'),
  ])
  rides.value = ridesResponse.data.rides || []
  drivers.value = driversResponse.data.drivers || []
}

onMounted(loadAll)
</script>
