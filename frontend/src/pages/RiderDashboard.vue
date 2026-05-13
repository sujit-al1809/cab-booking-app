<template>
  <section class="grid">
    <article class="panel">
      <h2>Book a ride</h2>
      <form class="list" @submit.prevent="bookRide">
        <div class="field-grid">
          <label>
            Pickup
            <input v-model="booking.pickup" required />
          </label>
          <label>
            Dropoff
            <input v-model="booking.dropoff" required />
          </label>
        </div>
        <div class="field-grid">
          <label>
            Distance km
            <input v-model="booking.distance_km" type="number" min="1" step="0.1" required />
          </label>
          <label>
            Payment method
            <select v-model="booking.method">
              <option>Cash</option>
              <option>Card</option>
              <option>UPI</option>
            </select>
          </label>
        </div>
        <button class="primary" type="button" @click="estimateFare">Estimate fare</button>
        <button class="secondary" type="submit">Book ride</button>
      </form>
      <p v-if="fareEstimate" class="badge">Estimated fare: ${{ fareEstimate }}</p>
      <p v-if="message" class="muted">{{ message }}</p>
    </article>

    <article class="panel">
      <div class="row">
        <h2>My rides</h2>
        <button class="secondary" @click="loadHistory">Refresh</button>
      </div>
      <div class="list">
        <div v-for="ride in rides" :key="ride.id" class="item">
          <strong>#{{ ride.id }} · {{ ride.status }}</strong>
          <p>{{ ride.pickup }} → {{ ride.dropoff }}</p>
          <p class="muted">Fare ${{ ride.fare }} · Driver {{ ride.driver_name || 'Pending assignment' }}</p>
        </div>
      </div>
    </article>
  </section>
</template>

<script setup>
import { onMounted, reactive, ref, getCurrentInstance } from 'vue'

const api = getCurrentInstance().appContext.config.globalProperties.$api
const rides = ref([])
const message = ref('')
const fareEstimate = ref('')
const booking = reactive({
  pickup: '',
  dropoff: '',
  distance_km: 5,
  method: 'Cash',
})

async function loadHistory() {
  const response = await api.get('/rides/history')
  rides.value = response.data.rides || []
}

async function estimateFare() {
  const response = await api.post('/rides/estimate-fare', { distance_km: booking.distance_km })
  fareEstimate.value = response.data.fare.toFixed(2)
}

async function bookRide() {
  try {
    const response = await api.post('/rides/book', booking)
    message.value = `Ride booked: #${response.data.ride.id}`
    await loadHistory()
  } catch (error) {
    message.value = error.response?.data?.error || error.response?.data?.message || 'Booking failed'
  }
}

onMounted(loadHistory)
</script>
