<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <button @click="goBack" class="btn btn-sm btn-outline-secondary mb-2">← Back to Chapters</button>
        <h1>Quizzes for: <span class="text-primary">{{ chapter.name }}</span></h1>
      </div>
      <button class="btn btn-primary" @click="openAddModal">Add New Quiz</button>
    </div>

    <!-- Loading and Error Handling -->
    <div v-if="loading" class="alert alert-info">Loading quizzes...</div>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <!-- Quizzes Table -->
    <div v-if="!loading && !error" class="card">
      <div class="card-body">
        <table class="table table-striped table-hover">
          <thead>
            <tr>
              <th scope="col">#ID</th>
              <th scope="col">Title</th>
              <th scope="col" class="remarks-col">Remarks</th>
              <th scope="col">Duration (mins)</th>
              <th scope="col">Start Time (UTC)</th>
              <th scope="col" class="text-end">Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="quizzes.length === 0">
              <td colspan="6" class="text-center">No quizzes found for this chapter.</td>
            </tr>
            <tr v-for="quiz in quizzes" :key="quiz.id">
              <th scope="row">{{ quiz.id }}</th>
              <td>{{ quiz.title }}</td>
              <td class="remarks-col" :title="quiz.remarks">{{ quiz.remarks }}</td>
              <td>{{ quiz.time_duration }}</td>
              <td>{{ formatDateTime(quiz.start_time) || 'Not scheduled' }}</td>
              <td class="text-end">
              <router-link :to="`/admin/quizzes/${quiz.id}/questions`" class="btn btn-sm btn-success me-2">
                Questions
              </router-link>
                <button class="btn btn-sm btn-secondary me-2" @click="openEditModal(quiz)">Edit</button>
                <button class="btn btn-sm btn-danger" @click="handleDeleteQuiz(quiz.id)">Delete</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Add/Edit Modal -->
    <div v-if="showModal" class="modal fade show" style="display: block;" @click.self="closeModal">
      <div class="modal-dialog">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">{{ isEditMode ? 'Edit Quiz' : 'Add New Quiz' }}</h5>
            <button type="button" class="btn-close" @click="closeModal"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="handleSubmit">
              <div v-if="modalError" class="alert alert-danger">{{ modalError }}</div>
              <div class="mb-3">
                <label for="quizTitle" class="form-label">Title</label>
                <input type="text" class="form-control" id="quizTitle" v-model="formState.title" required />
              </div>
              <div class="mb-3">
                <label for="quizDuration" class="form-label">Duration (in minutes)</label>
                <input type="number" class="form-control" id="quizDuration" v-model.number="formState.time_duration" required />
              </div>
              <div class="mb-3">
                <label for="quizStartTime" class="form-label">Start Time (UTC)</label>
                <input type="datetime-local" class="form-control" id="quizStartTime" v-model="formState.start_time" />
              </div>
              <div class="mb-3">
                <label for="quizRemarks" class="form-label">Remarks (Optional)</label>
                <textarea class="form-control" id="quizRemarks" v-model="formState.remarks" rows="3"></textarea>
              </div>
              <div class="modal-footer pb-0">
                <button type="button" class="btn btn-secondary" @click="closeModal">Close</button>
                <button type="submit" class="btn btn-primary">{{ isEditMode ? 'Save Changes' : 'Create Quiz' }}</button>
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
import { useRoute, useRouter } from 'vue-router';
import apiClient from '../../services/api';
import { formatDateTime } from '../../utils/formatters';

const route = useRoute();
const router = useRouter();
const chapterId = route.params.chapterId;


const chapter = ref({});
const quizzes = ref([]);
const loading = ref(true);
const error = ref(null);
const modalError = ref(null);
const showModal = ref(false);
const isEditMode = ref(false);
const formState = ref({
  id: null,
  title: '',
  time_duration: 60,
  start_time: '',
  remarks: ''
});

const fetchData = async () => {
  try {
    loading.value = true;
    error.value = null;
    const chapterResponse = await apiClient.get(`/admin/chapters/${chapterId}`);
    chapter.value = chapterResponse.data;
    const quizzesResponse = await apiClient.get(`/admin/chapters/${chapterId}/quizzes`);
    quizzes.value = quizzesResponse.data;
  } catch (err) {
    error.value = 'Failed to fetch data. ' + (err.response?.data?.msg || err.message);
  } finally {
    loading.value = false;
  }
};

const handleDeleteQuiz = async (quizId) => {
  if (!confirm('Are you sure you want to delete this quiz?')) return;
  try {
    await apiClient.delete(`/admin/quizzes/${quizId}`);
    await fetchData();
  } catch (err) {
    error.value = 'Failed to delete quiz. ' + (err.response?.data?.msg || err.message);
  }
};

const goBack = () => {
  if (chapter.value.subject_id) {
    router.push(`/admin/subjects/${chapter.value.subject_id}/chapters`);
  } else {
    router.push('/admin/subjects');
  }
};

const resetForm = () => {
  formState.value = { id: null, title: '', time_duration: 60, date_of_quiz: '', remarks: '' };
  modalError.value = null;
};

const openAddModal = () => {
  resetForm();
  isEditMode.value = false;
  showModal.value = true;
};

const openEditModal = (quiz) => {
  resetForm();
  formState.value = { ...quiz };
  if (quiz.start_time) {
    quiz.start_time = quiz.start_time.slice(0, 16);
  }
  formState.value = { ...quiz };
  isEditMode.value = true;
  showModal.value = true;
};

const closeModal = () => {
  showModal.value = false;
};

const handleSubmit = async () => {
  try {
    modalError.value = null;

    const payload = { ...formState.value };
    if (!payload.date_of_quiz) {
      delete payload.date_of_quiz;
    }

    if (isEditMode.value) {
      await apiClient.put(`/admin/quizzes/${formState.value.id}`, payload);
    } else {
      await apiClient.post(`/admin/chapters/${chapterId}/quizzes`, payload);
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

<style scoped>
.remarks-col {
  max-width: 500px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
</style>