<template>
  <div class="container mt-5">
    <div class="text-center mb-4">
      <h1 class="display-4">Quiz Master</h1>
    </div>
    
    <div class="row justify-content-center">
      <div class="col-md-6 col-lg-5">
        <div class="card">
          <div class="card-header">
            <h4>User Registration</h4>
          </div>
          <div class="card-body">
            <form @submit.prevent="handleRegister">
              <!-- Success/Error Messages -->
              <div v-if="error" class="alert alert-danger">{{ error }}</div>
              <div v-if="successMessage" class="alert alert-success">{{ successMessage }}</div>

              <div class="mb-3">
                <label for="fullName" class="form-label">Full Name</label>
                <input type="text" class="form-control" id="fullName" v-model="form.full_name" required />
              </div>
              <div class="mb-3">
                <label for="username" class="form-label">Username</label>
                <input type="text" class="form-control" id="username" v-model="form.username" required />
              </div>
              <div class="mb-3">
                <label for="email" class="form-label">Email Address</label>
                <input type="email" class="form-control" id="email" v-model="form.email" required />
              </div>
              <div class="mb-3">
                <label for="password" class="form-label">Password</label>
                <input type="password" class="form-control" id="password" v-model="form.password" required />
              </div>
              <div class="mb-3">
                <label for="qualification" class="form-label">Qualification (Optional)</label>
                <input type="text" class="form-control" id="qualification" v-model="form.qualification" />
              </div>
              <div class="mb-3">
                <label for="dob" class="form-label">Date of Birth (Optional)</label>
                <input type="date" class="form-control" id="dob" v-model="form.dob" />
              </div>
              
              <button type="submit" class="btn btn-primary w-100 mb-3" :disabled="loading">
                <span v-if="loading" class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span>
                {{ loading ? 'Registering...' : 'Register' }}
              </button>

              <div class="text-center">
                <router-link to="/login">Already have an account? Login</router-link>
              </div>
            </form>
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

const form = ref({
  full_name: '',
  username: '',
  email: '',
  password: '',
  qualification: '',
  dob: '',
});

const loading = ref(false);
const error = ref(null);
const successMessage = ref(null);
const router = useRouter();

const handleRegister = async () => {
  try {
    loading.value = true;
    error.value = null;
    successMessage.value = null;

    await apiClient.post('/auth/register', form.value);
    
    successMessage.value = 'Registration successful! Redirecting to login...';

    // Wait a moment before redirecting so the user can see the success message
    setTimeout(() => {
      router.push('/login');
    }, 2000);

  } catch (err) {
    error.value = err.response?.data?.msg || 'An error occurred during registration.';
  } finally {
    loading.value = false;
  }
};
</script>