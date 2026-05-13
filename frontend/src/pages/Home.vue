<template>
  <section class="hero">
    <span class="badge">Full-stack cab booking platform</span>
    <h2>Book rides, track drivers, predict surge, and manage payouts.</h2>
    <p class="muted">
      Built with Flask, SQLAlchemy, Flask-Security, Vue, Axios, and optional Celery/Redis support.
    </p>
    <div class="actions">
      <RouterLink class="primary" to="/register">Create account</RouterLink>
      <RouterLink class="secondary" to="/surge">Check surge prediction</RouterLink>
    </div>
  </section>

  <section class="grid">
    <article class="card">
      <h3>Rider flow</h3>
      <p>Estimate fare, book a ride, and view ride history.</p>
    </article>
    <article class="card">
      <h3>Driver flow</h3>
      <p>Accept assigned rides, update statuses, and monitor earnings.</p>
    </article>
    <article class="card">
      <h3>Admin flow</h3>
      <p>Inspect all rides, manage drivers, and review operational reports.</p>
    </article>
  </section>
</template>

<script setup>
import { RouterLink } from 'vue-router'
</script>
