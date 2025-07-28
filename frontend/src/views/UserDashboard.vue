<template>
  <div>
    <h2>Welcome! Choose a Subject to Begin</h2>
    <hr />

    <div v-if="loading" class="alert alert-info">Loading content...</div>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <!-- Accordion for Subjects -->
    <div v-if="!loading && !error" class="accordion" id="subjectsAccordion">
      <div v-for="subject in subjects" :key="subject.id" class="accordion-item">
        <h2 class="accordion-header" :id="'heading' + subject.id">
          <button class="accordion-button collapsed" type="button" data-bs-toggle="collapse" :data-bs-target="'#collapse' + subject.id">
            <strong>{{ subject.name }}</strong>
          </button>
        </h2>
        <div :id="'collapse' + subject.id" class="accordion-collapse collapse" :data-bs-parent="'#subjectsAccordion'">
          <div class="accordion-body">
            <p>{{ subject.description }}</p>
            <div v-for="chapter in subject.chapters" :key="chapter.id" class="mb-3">
              <h5>{{ chapter.name }}</h5>
              <ul class="list-group">
                <li v-if="chapter.quizzes.length === 0" class="list-group-item">No quizzes available for this chapter yet.</li>
                <li v-for="quiz in chapter.quizzes" :key="quiz.id" class="list-group-item d-flex justify-content-between align-items-center">
                  <div>
                    {{ quiz.title }}
                    <span class="badge bg-secondary ms-2">{{ quiz.time_duration }} mins</span>
                  </div>
                  
                  <router-link :to="`/quiz/${quiz.id}`" class="btn btn-success">
                    Start Quiz
                  </router-link>
                </li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import apiClient from '../services/api';

const subjects = ref([]);
const loading = ref(true);
const error = ref(null);

const fetchContent = async () => {
  try {
    loading.value = true;
    error.value = null;
    const response = await apiClient.get('/subjects');
    subjects.value = response.data;
  } catch (err) {
    error.value = 'Failed to load content. ' + (err.response?.data?.msg || err.message);
  } finally {
    loading.value = false;
  }
};

onMounted(() => {
  fetchContent();
});
</script>