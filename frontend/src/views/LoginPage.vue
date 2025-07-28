<template>
  <div class="container mt-5">
    <div class="row justify-content-center">
      <div class="col-md-6 col-lg-4">
        <div class="card">
          <div class="card-header">
            <h4>User Login</h4>
          </div>
          <div class="card-body">
            <form @submit.prevent="handleLogin">
              <div v-if="error" class="alert alert-danger">{{ error }}</div>
              <div class="mb-3">
                <label for="identifier" class="form-label">Username or Email</label>
                <input type="text" class="form-control" id="identifier" v-model="identifier" required />
              </div>
              <div class="mb-3">
                <label for="password" class="form-label">Password</label>
                <input type="password" class="form-control" id="password" v-model="password" required />
              </div>
              <button type="submit" class="btn btn-primary w-100">Login</button>
            </form>
            <div class="text-center mt-3">
              <router-link to="/register">Don't have an account? Create one</router-link>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import apiClient from '../services/api';

const identifier = ref('');
const password = ref('');
const error = ref(null);
const router = useRouter();

const handleLogin = async () => {
  try {
    error.value = null;
    const response = await apiClient.post('/auth/login', {
      identifier: identifier.value,
      password: password.value,
    });
    
    localStorage.setItem('accessToken', response.data.access_token);

    const decodedToken = JSON.parse(atob(response.data.access_token.split('.')[1]));
    
    if (decodedToken.role === 'admin') {
      router.push('/admin/dashboard');
    } else {
      // We'll create the user dashboard later
      // For now, just log an error or redirect to a placeholder
      error.value = "User dashboard not available yet.";
      // router.push('/dashboard'); 
    }

  } catch (err) {
    error.value = err.response?.data?.msg || 'An error occurred during login.';
    localStorage.removeItem('accessToken');
  }
};
</script>