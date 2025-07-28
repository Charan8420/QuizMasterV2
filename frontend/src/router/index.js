import { createRouter, createWebHistory } from 'vue-router';
import LoginPage from '../views/LoginPage.vue';
import RegisterPage from '../views/RegisterPage.vue';
import AdminLayout from '../views/admin/AdminLayout.vue';
import AdminDashboard from '../views/admin/AdminDashboard.vue';
import SubjectManagement from '../views/admin/SubjectManagement.vue';
import ChapterManagement from '../views/admin/ChapterManagement.vue';
import QuizManagement from '../views/admin/QuizManagement.vue';
import QuestionManagement from '../views/admin/QuestionManagement.vue';
import UserManagement from '../views/admin/UserManagement.vue';
import UserLayout from '../views/UserLayout.vue';
import UserDashboard from '../views/UserDashboard.vue';
import QuizAttempt from '../views/QuizAttempt.vue';
import MyScores from '../views/MyScores.vue';

function decodeJwt(token) {
  try {
    return JSON.parse(atob(token.split('.')[1]));
  } catch (e) {
    return null;
  }
}

function isLoggedIn() {
  const token = localStorage.getItem('accessToken');
  return !!token;
}

function redirectIfLoggedIn(to, from, next) {
  if (isLoggedIn()) {
    const decodedToken = decodeJwt(localStorage.getItem('accessToken'));
    if (decodedToken && decodedToken.role === 'admin') {
      next('/admin/dashboard');
    } else {
      next('/dashboard');
    }
  } else {
    next();
  }
}

function requireAuth(to, from, next) {
  if (!isLoggedIn()) {
    next('/login');
  } else {
    next();
  }
}

function requireAdmin(to, from, next) {
  if (!isLoggedIn()) {
    next('/login');
    return;
  }
  const decodedToken = decodeJwt(localStorage.getItem('accessToken'));
  if (decodedToken && decodedToken.role === 'admin') {
    next();
  } else {
    next('/dashboard');
  }
}

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: LoginPage,
    beforeEnter: redirectIfLoggedIn
  },
  {
    path: '/register',
    name: 'Register',
    component: RegisterPage,
    beforeEnter: redirectIfLoggedIn
  },
  {
    path: '/admin',
    component: AdminLayout,
    beforeEnter: requireAdmin,
    children: [
      { path: '', redirect: { name: 'AdminDashboard' } },
      { path: 'dashboard', name: 'AdminDashboard', component: AdminDashboard },
      { path: 'subjects', name: 'SubjectManagement', component: SubjectManagement },
      { path: 'subjects/:subjectId/chapters', name: 'ChapterManagement', component: ChapterManagement },
      { path: 'chapters/:chapterId/quizzes', name: 'QuizManagement', component: QuizManagement },
      { path: 'quizzes/:quizId/questions', name: 'QuestionManagement', component: QuestionManagement },
      { path: 'users', name: 'UserManagement', component: UserManagement }
    ],
  },
  {
    path: '/',
    component: UserLayout,
    beforeEnter: requireAuth,
    children: [
      { path: '', redirect: '/dashboard' },
      { path: 'dashboard', name: 'UserDashboard', component: UserDashboard },
      { path: 'quiz/:quizId', name: 'QuizAttempt', component: QuizAttempt, props: true },
      { path: 'scores', name: 'MyScores', component: MyScores }
    ]
  },
  {
    path: '/',
    redirect: '/dashboard'
  }
];

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes,
});

export default router;