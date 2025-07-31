<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h1>Subject Management</h1>
      <button class="btn btn-primary" @click="openAddModal">
        Add New Subject
      </button>
    </div>

    <!-- Search Bar -->
    <div class="mb-3">
      <input 
        type="text" 
        class="form-control" 
        placeholder="Search subjects by name..." 
        v-model="searchTerm"
        @input="fetchSubjects" 
      />
    </div>

    <!-- Loading and Error Handling -->
    <div v-if="loading" class="alert alert-info">Loading subjects...</div>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <!-- Subjects Table -->
    <div v-if="!loading && !error" class="card">
      <div class="card-body">
        <table class="table table-striped table-hover">
          <thead>
            <tr>
              <th scope="col">#ID</th>
              <th scope="col">Name</th>
              <th scope="col">Description</th>
              <th scope="col" class="text-end">Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="subjects.length === 0">
              <td colspan="4" class="text-center">No subjects found.</td>
            </tr>
            <tr v-for="subject in subjects" :key="subject.id">
              <th scope="row">{{ subject.id }}</th>
              <td>{{ subject.name }}</td>
              <td>{{ subject.description }}</td>
              <td class="text-end">
                <router-link :to="`/admin/subjects/${subject.id}/chapters`" class="btn btn-sm btn-info me-2">
                    Chapters
                </router-link>
                <button class="btn btn-sm btn-secondary me-2" @click="openEditModal(subject)">Edit</button>
                <button class="btn btn-sm btn-danger" @click="handleDeleteSubject(subject.id)">Delete</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Add/Edit Modal -->
    <!-- We now use v-if to control the entire modal's existence -->
    <div v-if="showModal" class="modal fade show" style="display: block;" @click.self="closeModal">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">{{ isEditMode ? 'Edit Subject' : 'Add New Subject' }}</h5>
            <button type="button" class="btn-close" @click="closeModal"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="handleSubmit">
              <div v-if="modalError" class="alert alert-danger">{{ modalError }}</div>
              <div class="mb-3">
                <label for="subjectName" class="form-label">Name</label>
                <input type="text" class="form-control" id="subjectName" v-model="formState.name" required />
              </div>
              <div class="mb-3">
                <label for="subjectDescription" class="form-label">Description</label>
                <textarea class="form-control" id="subjectDescription" v-model="formState.description" rows="3"></textarea>
              </div>
              <div class="modal-footer pb-0">
                <button type="button" class="btn btn-secondary" @click="closeModal">Close</button>
                <button type="submit" class="btn btn-primary">{{ isEditMode ? 'Save Changes' : 'Create Subject' }}</button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
    <!-- The backdrop is also controlled by Vue's state -->
    <div v-if="showModal" class="modal-backdrop fade show"></div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import apiClient from '../../services/api';

// --- STATE MANAGEMENT ---
const subjects = ref([]);
const loading = ref(true);
const error = ref(null);
const modalError = ref(null);
const searchTerm = ref('');

// Single state for modal visibility and mode
const showModal = ref(false);
const isEditMode = ref(false);

// Single state object for the form
const formState = ref({
  id: null,
  name: '',
  description: '',
});

// --- API & BUSINESS LOGIC ---
const fetchSubjects = async () => {
  try {
    loading.value = true;
    error.value = null;
    const response = await apiClient.get('/admin/subjects', {
      params: {
        search: searchTerm.value
      }
    });
    subjects.value = response.data;
  } catch (err) {
    error.value = 'Failed to fetch subjects. ' + (err.response?.data?.msg || err.message);
  } finally {
    loading.value = false;
  }
};

const handleDeleteSubject = async (subjectId) => {
  if (!confirm('Are you sure you want to delete this subject?')) {
    return;
  }
  try {
    await apiClient.delete(`/admin/subjects/${subjectId}`);
    await fetchSubjects();
  } catch (err) {
    error.value = 'Failed to delete subject. ' + (err.response?.data?.msg || err.message);
  }
};

// --- MODAL CONTROLS & FORM LOGIC ---
const resetForm = () => {
  formState.value = { id: null, name: '', description: '' };
  modalError.value = null;
};

const openAddModal = () => {
  resetForm();
  isEditMode.value = false;
  showModal.value = true;
};

const openEditModal = (subject) => {
  resetForm();
  // Copy data into the form state
  formState.value = { ...subject };
  isEditMode.value = true;
  showModal.value = true;
};

const closeModal = () => {
  showModal.value = false;
};

const handleSubmit = async () => {
  try {
    modalError.value = null;
    if (isEditMode.value) {
      // Update logic
      await apiClient.put(`/admin/subjects/${formState.value.id}`, formState.value);
    } else {
      // Create logic
      await apiClient.post('/admin/subjects', formState.value);
    }
    // Success!
    closeModal();
    await fetchSubjects(); // Refresh the data
  } catch (err) {
    modalError.value = err.response?.data?.msg || 'An error occurred.';
  }
};

// --- LIFECYCLE HOOK ---
onMounted(() => {
  fetchSubjects();
});
</script>

<style scoped>
.modal.show {
  background-color: rgba(0, 0, 0, 0.5); /* Optional: dimmed background */
}
.table {
  vertical-align: middle;
}
</style>