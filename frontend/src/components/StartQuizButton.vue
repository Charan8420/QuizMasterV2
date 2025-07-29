<template>
  <button class="btn btn-success" @click="handleStartQuiz" :disabled="isLoading">
    <span v-if="isLoading" class="spinner-border spinner-border-sm me-1"></span>
    Start Quiz
  </button>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import apiClient from '../services/api';

const props = defineProps({
  quizId: {
    type: Number,
    required: true,
  },
});

const emit = defineEmits(['attemptFailed']);

const isLoading = ref(false);
const router = useRouter();

const handleStartQuiz = async () => {
  isLoading.value = true;
  emit('attemptFailed', null);

  try {
    await apiClient.get(`/quizzes/${props.quizId}/attempt`);
    router.push(`/quiz/${props.quizId}`);
  } catch (err) {
    // EMIT the error message to the parent
    const errorMessage = err.response?.data?.msg || "This quiz cannot be started right now.";
    emit('attemptFailed', errorMessage);
  } finally {
    isLoading.value = false;
  }
};
</script>