<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <button @click="goBack" class="btn btn-sm btn-outline-secondary mb-2">← Back to Quizzes</button>
        <h1>Questions for: <span class="text-primary">{{ quiz.title }}</span></h1>
      </div>
      <button class="btn btn-primary" @click="openAddModal">Add New Question</button>
    </div>

    <div v-if="loading" class="alert alert-info">Loading questions...</div>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <div v-if="!loading && !error" class="card">
      <div class="card-body">
        <div v-if="questions.length === 0" class="text-center">No questions found for this quiz.</div>
        <!-- Using a list group for better display of questions -->
        <ul v-else class="list-group">
          <li v-for="q in questions" :key="q.id" class="list-group-item mb-3">
            <div class="d-flex justify-content-between align-items-start">
              <h6 class="mb-1">{{ q.question_statement }}</h6>
              <div>
                <button class="btn btn-sm btn-secondary me-2" @click="openEditModal(q)">Edit</button>
                <button class="btn btn-sm btn-danger" @click="handleDeleteQuestion(q.id)">Delete</button>
              </div>
            </div>
            <ul class="list-unstyled mt-2">
              <li :class="{ 'text-success fw-bold': q.correct_option === 1 }">1. {{ q.option1 }}</li>
              <li :class="{ 'text-success fw-bold': q.correct_option === 2 }">2. {{ q.option2 }}</li>
              <li :class="{ 'text-success fw-bold': q.correct_option === 3 }">3. {{ q.option3 }}</li>
              <li :class="{ 'text-success fw-bold': q.correct_option === 4 }">4. {{ q.option4 }}</li>
            </ul>
          </li>
        </ul>
      </div>
    </div>

    <!-- Add/Edit Modal -->
    <div v-if="showModal" class="modal fade show" style="display: block;" @click.self="closeModal">
      <div class="modal-dialog modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">{{ isEditMode ? 'Edit Question' : 'Add New Question' }}</h5>
            <button type="button" class="btn-close" @click="closeModal"></button>
          </div>
          <div class="modal-body">
            <form @submit.prevent="handleSubmit">
              <div v-if="modalError" class="alert alert-danger">{{ modalError }}</div>
              <div class="mb-3">
                <label class="form-label">Question Statement</label>
                <textarea class="form-control" v-model="formState.question_statement" rows="3" required></textarea>
              </div>
              <div class="row">
                <div class="col-md-6 mb-3">
                  <label class="form-label">Option 1</label>
                  <input type="text" class="form-control" v-model="formState.option1" required />
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">Option 2</label>
                  <input type="text" class="form-control" v-model="formState.option2" required />
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">Option 3</label>
                  <input type="text" class="form-control" v-model="formState.option3" required />
                </div>
                <div class="col-md-6 mb-3">
                  <label class="form-label">Option 4</label>
                  <input type="text" class="form-control" v-model="formState.option4" required />
                </div>
              </div>
              <div class="mb-3">
                <label class="form-label">Correct Option (1-4)</label>
                <input type="number" class="form-control" v-model.number="formState.correct_option" min="1" max="4" required />
              </div>
              <div class="modal-footer pb-0">
                <button type="button" class="btn btn-secondary" @click="closeModal">Close</button>
                <button type="submit" class="btn btn-primary">{{ isEditMode ? 'Save Changes' : 'Create Question' }}</button>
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

const route = useRoute();
const router = useRouter();
const quizId = route.params.quizId;

// --- STATE ---
const quiz = ref({});
const questions = ref([]);
const loading = ref(true);
const error = ref(null);
const modalError = ref(null);
const showModal = ref(false);
const isEditMode = ref(false);
const formState = ref({});

// --- API & BUSINESS LOGIC ---
const fetchData = async () => {
  try {
    loading.value = true;
    error.value = null;
    const quizResponse = await apiClient.get(`/admin/quizzes/${quizId}`);
    quiz.value = quizResponse.data;
    const questionsResponse = await apiClient.get(`/admin/quizzes/${quizId}/questions`);
    questions.value = questionsResponse.data;
  } catch (err) {
    error.value = 'Failed to fetch data. ' + (err.response?.data?.msg || err.message);
  } finally {
    loading.value = false;
  }
};

const handleDeleteQuestion = async (questionId) => {
  if (!confirm('Are you sure you want to delete this question?')) return;
  try {
    await apiClient.delete(`/admin/questions/${questionId}`);
    await fetchData();
  } catch (err) {
    error.value = 'Failed to delete question. ' + (err.response?.data?.msg || err.message);
  }
};

const goBack = () => {
  if (quiz.value.chapter_id) {
    router.push(`/admin/chapters/${quiz.value.chapter_id}/quizzes`);
  } else {
    // Fallback, might need to fetch chapter then subject to go back further
    router.go(-1); // Simple back navigation
  }
};

// --- MODAL & FORM ---
const resetForm = () => {
  formState.value = {
    id: null,
    question_statement: '',
    option1: '', option2: '', option3: '', option4: '',
    correct_option: 1
  };
  modalError.value = null;
};

const openAddModal = () => {
  resetForm();
  isEditMode.value = false;
  showModal.value = true;
};

const openEditModal = (question) => {
  resetForm();
  formState.value = { ...question };
  isEditMode.value = true;
  showModal.value = true;
};

const closeModal = () => {
  showModal.value = false;
};

const handleSubmit = async () => {
  try {
    modalError.value = null;
    // Payload is the same as formState
    if (isEditMode.value) {
      await apiClient.put(`/admin/questions/${formState.value.id}`, formState.value);
    } else {
      await apiClient.post(`/admin/quizzes/${quizId}/questions`, formState.value);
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