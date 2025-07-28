<template>
  <div>
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h1>My Quiz History</h1>
    </div>

    <div v-if="loading" class="alert alert-info">Loading scores...</div>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <div v-if="!loading && !error" class="card">
      <div class="card-body">
        <table class="table table-hover">
          <thead>
            <tr>
              <th scope="col">Quiz Title</th>
              <th scope="col">Subject / Chapter</th>
              <th scope="col">Score</th>
              <th scope="col">Percentage</th>
              <th scope="col">Attempted On</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="scores.length === 0">
              <td colspan="5" class="text-center">You have not attempted any quizzes yet.</td>
            </tr>
            <tr v-for="score in scores" :key="score.score_id">
              <td>{{ score.quiz_title }}</td>
              <td>{{ score.subject_name }} / {{ score.chapter_name }}</td>
              <td>{{ score.total_scored }} / {{ score.total_questions }}</td>
              <td>
                <span :class="['badge', getBadgeClass(score.percentage)]">
                  {{ score.percentage }}%
                </span>
              </td>
              <td>{{ formatDateTime(score.attempted_on) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import apiClient from '../services/api';

const scores = ref([]);
const loading = ref(true);
const error = ref(null);

const fetchScores = async () => {
  try {
    loading.value = true;
    error.value = null;
    const response = await apiClient.get('/scores');
    scores.value = response.data;
  } catch (err) {
    error.value = 'Failed to fetch scores. ' + (err.response?.data?.msg || err.message);
  } finally {
    loading.value = false;
  }
};

// Helper function to format the date for better readability
const formatDateTime = (isoString) => {
  if (!isoString) return 'N/A';
  const date = new Date(isoString + 'Z'); // Ensure the date is treated as UTC
  return date.toLocaleString('en-US', {
    dateStyle: 'medium',
    timeStyle: 'short'
  });
};

// Helper function to color-code the percentage badge
const getBadgeClass = (percentage) => {
  if (percentage >= 80) return 'bg-success';
  if (percentage >= 50) return 'bg-warning text-dark';
  return 'bg-danger';
};

onMounted(() => {
  fetchScores();
});
</script>

<style scoped>
.table {
  vertical-align: middle;
}
</style>