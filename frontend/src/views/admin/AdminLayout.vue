<template>
  <div class="d-flex">
    <nav class="sidebar bg-dark text-white p-3">
      <h4>Quiz Master</h4>
      <hr />
      <ul class="nav nav-pills flex-column mb-auto">
        <li class="nav-item">
          <router-link to="/admin/dashboard" class="nav-link text-white" active-class="active">Dashboard</router-link>
        </li>
        <li>
          <router-link to="/admin/subjects" class="nav-link text-white" active-class="active">Subjects</router-link>
        </li>
        <li>
          <router-link to="/admin/users" class="nav-link text-white" active-class="active">Users</router-link>
        </li>
        <!-- Add more links for chapters, quizzes, users here -->
      </ul>
      <hr />
      <button class="btn btn-danger" @click="logout">Logout</button>
    </nav>

    <!-- Main Content -->
    <main class="content p-4">
      <RouterView />
    </main>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router';

const router = useRouter();

const logout = () => {
  localStorage.removeItem('accessToken');
  router.push('/login');
};
</script>

<style scoped>
.sidebar {
  min-height: 100vh;
  width: 280px;
}
.content {
  flex-grow: 1;
}
.nav-link.active {
  background-color: #0d6efd !important;
}
</style>