<template>
  <div class="quiz-container">
    <div v-if="loading" class="alert alert-info">Loading quiz...</div>
    <div v-if="error" class="alert alert-danger">{{ error }}</div>

    <!-- Quiz Header -->
    <div v-if="!loading && quiz.title" class="quiz-header card mb-4">
      <div class="card-body d-flex justify-content-between align-items-center">
        <h3 class="card-title mb-0">{{ quiz.title }}</h3>
        <div class="timer fs-4">
          <span class="badge bg-primary">{{ formattedTime }}</span>
        </div>
      </div>
    </div>

    <!-- Quiz Content -->
    <div v-if="!loading && !quizFinished" class="quiz-content card">
      <div class="card-body">
        <h5 class="card-subtitle mb-2 text-muted">Question {{ currentQuestionIndex + 1 }} of {{ quiz.questions.length }}</h5>
        <p class="card-text fs-5">{{ currentQuestion.question_statement }}</p>
        <hr />
        <div class="options">
          <div v-for="(option, index) in options" :key="index" class="form-check mb-3">
            <input 
              class="form-check-input" 
              type="radio" 
              :name="'question' + currentQuestion.id" 
              :id="'option' + (index + 1)"
              :value="index + 1"
              v-model="userAnswers[currentQuestion.id]">
            <label class="form-check-label" :for="'option' + (index + 1)">
              {{ option }}
            </label>
          </div>
        </div>
        <div class="navigation-buttons mt-4 d-flex justify-content-between">
          <button class="btn btn-secondary" @click="prevQuestion" :disabled="currentQuestionIndex === 0">Previous</button>
          <button v-if="currentQuestionIndex < quiz.questions.length - 1" class="btn btn-primary" @click="nextQuestion">Next</button>
          <button v-else class="btn btn-success" @click="finishQuiz">Submit Quiz</button>
        </div>
      </div>
    </div>

    <!-- Quiz Results -->
    <div v-if="quizFinished && results" class="quiz-results card">
        <div class="card-body text-center">
            <h4 class="card-title">Quiz Finished!</h4>
            <p class="fs-5">Your Score:</p>
            <p class="display-4">{{ results.score }} / {{ results.total_questions }}</p>
            <router-link to="/dashboard" class="btn btn-primary">Back to Dashboard</router-link>
        </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue';
import apiClient from '../services/api';

const props = defineProps({
  quizId: {
    type: String,
    required: true
  }
});

// --- STATE ---
const quiz = ref({});
const loading = ref(true);
const error = ref(null);
const quizFinished = ref(false);
const results = ref(null);

const currentQuestionIndex = ref(0);
const userAnswers = ref({});

let timerInterval = null;
const timeRemaining = ref(0);

// --- COMPUTED PROPERTIES ---
const currentQuestion = computed(() => quiz.value.questions?.[currentQuestionIndex.value] || {});
const options = computed(() => {
  if (!currentQuestion.value) return [];
  return [
    currentQuestion.value.option1,
    currentQuestion.value.option2,
    currentQuestion.value.option3,
    currentQuestion.value.option4,
  ];
});
const formattedTime = computed(() => {
  const minutes = Math.floor(timeRemaining.value / 60);
  const seconds = timeRemaining.value % 60;
  return `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
});

// --- METHODS ---
const startTimer = () => {
  timeRemaining.value = quiz.value.time_duration * 60;
  timerInterval = setInterval(() => {
    if (timeRemaining.value > 0) {
      timeRemaining.value--;
    } else {
      finishQuiz(); // Auto-submit when time runs out
    }
  }, 1000);
};

const nextQuestion = () => {
  if (currentQuestionIndex.value < quiz.value.questions.length - 1) {
    currentQuestionIndex.value++;
  }
};

const prevQuestion = () => {
  if (currentQuestionIndex.value > 0) {
    currentQuestionIndex.value--;
  }
};

const finishQuiz = async () => {
    clearInterval(timerInterval); // Stop the timer
    loading.value = true;
    error.value = null;
    try {
        const response = await apiClient.post(`/quizzes/${props.quizId}/submit`, {
            answers: userAnswers.value
        });
        results.value = response.data;
        quizFinished.value = true;
    } catch (err) {
        error.value = "Failed to submit quiz. " + (err.response?.data?.msg || err.message);
    } finally {
        loading.value = false;
    }
};

// --- LIFECYCLE HOOKS ---
onMounted(async () => {
  try {
    loading.value = true;
    error.value = null;
    const response = await apiClient.get(`/quizzes/${props.quizId}/attempt`);
    quiz.value = response.data;
    if (quiz.value.questions && quiz.value.questions.length > 0) {
      startTimer();
    } else {
      error.value = "This quiz has no questions.";
    }
  } catch (err) {
    error.value = "Failed to load quiz. " + (err.response?.data?.msg || err.message);
  } finally {
    loading.value = false;
  }
});

onUnmounted(() => {
  clearInterval(timerInterval);
});
</script>

<style scoped>
.quiz-container {
  max-width: 800px;
  margin: auto;
}
.options .form-check-label {
  cursor: pointer;
}
</style>