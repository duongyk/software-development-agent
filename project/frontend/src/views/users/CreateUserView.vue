<template>
  <main class="page-shell" aria-labelledby="page-title">
    <section class="page-card">
      <header class="page-header">
        <p class="eyebrow">User management</p>
        <h1 id="page-title">Create User</h1>
        <p class="page-description">
          Add a user to the system. The name and email address are validated before submission.
        </p>
      </header>

      <CreateUserForm />
    </section>
  </main>
</template>

<script setup lang="ts">
import CreateUserForm from '../../components/users/CreateUserForm.vue';
</script>
