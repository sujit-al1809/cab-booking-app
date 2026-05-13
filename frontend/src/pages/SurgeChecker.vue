<template>
  <section class="panel">
    <h2>Surge Checker</h2>
    <form class="field-grid" @submit.prevent="checkSurge">
      <label>
        Hour
        <input v-model="form.hour" type="number" min="0" max="23" required />
      </label>
      <label>
        Day of week
        <input v-model="form.day_of_week" type="number" min="0" max="6" required />
      </label>
      <label>
        Active rides
        <input v-model="form.active_rides" type="number" min="0" required />
      </label>
      <label>
        Available drivers
        <input v-model="form.available_drivers" type="number" min="1" required />
      </label>
      <button class="primary" type="submit">Predict surge</button>
    </form>
    <div v-if="result" class="item">
      <strong>{{ result.surge ? 'Surge likely' : 'No surge expected' }}</strong>
      <p>Multiplier: {{ result.multiplier }}</p>
      <p class="muted">{{ result.reason }}</p>
    </div>
  </section>
</template>

<script setup>
import { reactive, ref, getCurrentInstance } from 'vue'

const api = getCurrentInstance().appContext.config.globalProperties.$api
const result = ref(null)
const form = reactive({ hour: 18, day_of_week: 4, active_rides: 120, available_drivers: 30 })

async function checkSurge() {
  const response = await api.post('/predict-surge', form)
  result.value = response.data
}
</script>
