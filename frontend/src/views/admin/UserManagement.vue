<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h1>User Management</h1>
    </div>
    
    <div class="mb-3">
      <input 
        type="text" 
        class="form-control" 
        placeholder="Search users by name, username, or email..." 
        v-model="searchTerm"
        @input="fetchUsers" 
      />
    </div>

    <!-- Loading and Error Handling -->
    <div v-if="loading" class="alert alert-info">Loading users...</div>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <!-- Users Table -->
    <div v-if="!loading && !error" class="card">
      <div class="card-body">
        <table class="table table-striped table-hover">
          <thead>
            <tr>
              <th scope="col">#ID</th>
              <th scope="col">Full Name</th>
              <th scope="col">Username</th>
              <th scope="col">Email</th>
              <th scope="col">Qualification</th>
              <th scope="col">DOB</th>
              <th scope="col">Role</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="users.length === 0">
              <td colspan="6" class="text-center">No users found.</td>
            </tr>
            <tr v-for="user in users" :key="user.id">
              <th scope="row">{{ user.id }}</th>
              <td>{{ user.full_name }}</td>
              <td>{{ user.username }}</td>
              <td>{{ user.email }}</td>
              <td>{{ user.qualification || 'N/A' }}</td>
              <td>{{ user.dob || 'N/A' }}</td>
              <td>
                <span :class="['badge', user.role === 'admin' ? 'bg-primary' : 'bg-secondary']">
                  {{ user.role }}
                </span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import apiClient from '../../services/api';

const users = ref([]);
const loading = ref(true);
const error = ref(null);
const searchTerm = ref('');

const fetchUsers = async () => {
  try {
    loading.value = true;
    error.value = null;
    const response = await apiClient.get('/admin/users', {
      params: {
        search: searchTerm.value
      }
    });
    users.value = response.data;
  } catch (err) {
    error.value = 'Failed to fetch users. ' + (err.response?.data?.msg || err.message);
  } finally {
    loading.value = false;
  }
};

onMounted(() => {
  fetchUsers();
});
</script>

<style scoped>
.table {
  vertical-align: middle;
}
</style>