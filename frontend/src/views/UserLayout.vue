<template>
  <div>
    <!-- Navbar -->
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
      <div class="container-fluid">
        <router-link class="navbar-brand" to="/dashboard">Quiz Master</router-link>
        <div class="collapse navbar-collapse">
          <ul class="navbar-nav me-auto mb-2 mb-lg-0">
            <li class="nav-item">
              <router-link to="/dashboard" class="nav-link" active-class="active">Dashboard</router-link>
            </li>
            <li class="nav-item">
                <router-link to="/scores" class="nav-link" active-class="active">My Scores</router-link>
            </li>
          </ul>
          <button class="btn btn-danger" @click="logout">Logout</button>
        </div>
      </div>
    </nav>

    <!-- Main Content -->
    <main class="container mt-4">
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