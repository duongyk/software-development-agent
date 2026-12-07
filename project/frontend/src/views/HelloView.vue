<template>
  <section aria-labelledby="hello-title">
    <header class="page-header">
      <p class="eyebrow">Signed in as {{ authStore.user?.role }}</p>
      <h1 id="hello-title">Hello, {{ authStore.user?.email }}</h1>
      <p class="page-description">You are signed in and ready to continue.</p>
    </header>
  </section>
</template>

<script setup lang="ts">
import { useAuthStore } from '../stores/auth-store';

const authStore = useAuthStore();
</script>
