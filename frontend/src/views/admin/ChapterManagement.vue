<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <router-link to="/admin/subjects" class="btn btn-sm btn-outline-secondary mb-2">
          ← Back to Subjects
        </router-link>
        <h1>Chapters for: <span class="text-primary">{{ subject.name }}</span></h1>
      </div>
      <button class="btn btn-primary" @click="openAddModal">
        Add New Chapter
      </button>
    </div>

    <!-- Loading and Error Handling -->
    <div v-if="loading" class="alert alert-info">Loading chapters...</div>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <!-- Chapters Table -->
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
            <tr v-if="chapters.length === 0">
              <td colspan="4" class="text-center">No chapters found for this subject.</td>
            </tr>
            <tr v-for="chapter in chapters" :key="chapter.id">
              <th scope="row">{{ chapter.id }}</th>
              <td>{{ chapter.name }}</td>
              <td>{{ chapter.description }}</td>
              <td class="text-end">
                <router-link :to="`/admin/chapters/${chapter.id}/quizzes`" class="btn btn-sm btn-info me-2">
                    Quizzes
                </router-link>
                <button class="btn btn-sm btn-secondary me-2" @click="openEditModal(chapter)">Edit</button>
                <button class="btn btn-sm btn-danger" @click="handleDeleteChapter(chapter.id)">Delete</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Add/Edit Modal (Vue-controlled) -->
    <div v-if="showModal" class="modal fade show" style="display: block;" @click.self="closeModal">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">{{ isEditMode ? 'Edit Chapter' : 'Add New Chapter' }}</h5>
            <button type="button" class="btn-close" @click="closeModal"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="handleSubmit">
              <div v-if="modalError" class="alert alert-danger">{{ modalError }}</div>
              <div class="mb-3">
                <label for="chapterName" class="form-label">Name</label>
                <input type="text" class="form-control" id="chapterName" v-model="formState.name" required />
              </div>
              <div class="mb-3">
                <label for="chapterDescription" class="form-label">Description</label>
                <textarea class="form-control" id="chapterDescription" v-model="formState.description" rows="3"></textarea>
              </div>
              <div class="modal-footer pb-0">
                <button type="button" class="btn btn-secondary" @click="closeModal">Close</button>
                <button type="submit" class="btn btn-primary">{{ isEditMode ? 'Save Changes' : 'Create Chapter' }}</button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
    <div v-if="showModal" class="modal-backdrop fade show"></div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRoute } from 'vue-router';
import apiClient from '../../services/api';

const route = useRoute();
const subjectId = route.params.subjectId;


const subject = ref({});
const chapters = ref([]);
const loading = ref(true);
const error = ref(null);
const modalError = ref(null);
const showModal = ref(false);
const isEditMode = ref(false);
const formState = ref({ id: null, name: '', description: '' });


const fetchData = async () => {
  try {
    loading.value = true;
    error.value = null;

    const subjectResponse = await apiClient.get(`/admin/subjects/${subjectId}`);
    subject.value = subjectResponse.data;

    const chaptersResponse = await apiClient.get(`/admin/subjects/${subjectId}/chapters`);
    chapters.value = chaptersResponse.data;
  } catch (err) {
    error.value = 'Failed to fetch data. ' + (err.response?.data?.msg || err.message);
  } finally {
    loading.value = false;
  }
};

const handleDeleteChapter = async (chapterId) => {
  if (!confirm('Are you sure you want to delete this chapter?')) return;
  try {
    await apiClient.delete(`/admin/chapters/${chapterId}`);
    await fetchData();
  } catch (err) {
    error.value = 'Failed to delete chapter. ' + (err.response?.data?.msg || err.message);
  }
};

const resetForm = () => {
  formState.value = { id: null, name: '', description: '' };
  modalError.value = null;
};

const openAddModal = () => {
  resetForm();
  isEditMode.value = false;
  showModal.value = true;
};

const openEditModal = (chapter) => {
  resetForm();
  formState.value = { ...chapter };
  isEditMode.value = true;
  showModal.value = true;
};

const closeModal = () => {
  showModal.value = false;
};

const handleSubmit = async () => {
  try {
    modalError.value = null;
    const payload = { name: formState.value.name, description: formState.value.description };

    if (isEditMode.value) {
      await apiClient.put(`/admin/chapters/${formState.value.id}`, payload);
    } else {
      await apiClient.post(`/admin/subjects/${subjectId}/chapters`, payload);
    }
    closeModal();
    await fetchData();
  } catch (err) {
    modalError.value = err.response?.data?.msg || 'An error occurred.';
  }
};

onMounted(() => {
  fetchData();
});
</script>