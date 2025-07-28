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

function decodeJwt(token) {
  try {
    return JSON.parse(atob(token.split('.')[1]));
  } catch (e) {
    return null;
  }
}

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: LoginPage,
  },
  {
    path: '/register',
    name: 'Register',
    component: RegisterPage,
  },
  {
    path: '/admin',
    component: AdminLayout,
    beforeEnter: (to, from, next) => {
      const token = localStorage.getItem('accessToken');
      if (token) {
        const decodedToken = decodeJwt(token);
        if (decodedToken && decodedToken.role === 'admin') {
          next();
        } else {
          next('/login');
        }
      } else {
        next('/login');
      }
    },
    children: [
      { 
        path: '', 
        redirect: { name: 'AdminDashboard' } 
      },
      { 
        path: 'dashboard', 
        name: 'AdminDashboard', 
        component: AdminDashboard 
      },
      { 
        path: 'subjects', 
        name: 'SubjectManagement', 
        component: SubjectManagement 
      },
      { 
        path: 'subjects/:subjectId/chapters',
        name: 'ChapterManagement', 
        component: ChapterManagement 
      },
      { 
        path: 'chapters/:chapterId/quizzes',
        name: 'QuizManagement', 
        component: QuizManagement
      },
      { 
        path: 'quizzes/:quizId/questions',
        name: 'QuestionManagement', 
        component: QuestionManagement
      },
      { 
        path: 'users',
        name: 'UserManagement', 
        component: UserManagement
      },
    ],
  },
  {
    path: '/',
    redirect: '/login',
  },
];

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes,
});

export default router;