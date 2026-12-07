import { createRouter, createWebHistory } from 'vue-router';
import type { AuthRole } from '../models/auth';
import { setSessionExpiredHandler } from '../services/api-client';
import { useAuthStore } from '../stores/auth-store';

declare module 'vue-router' {
  interface RouteMeta {
    requiresAuth?: boolean;
    requiredRole?: AuthRole;
  }
}

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: () => import('../views/auth/LoginView.vue'),
    },
    {
      path: '/',
      component: () => import('../layouts/AuthenticatedLayout.vue'),
      meta: { requiresAuth: true },
      children: [
        {
          path: '',
          name: 'home',
          component: () => import('../views/HelloView.vue'),
        },
        {
          path: 'users/new',
          name: 'create-user',
          component: () => import('../views/users/CreateUserView.vue'),
          meta: { requiredRole: 'ADMIN' },
        },
      ],
    },
    {
      path: '/:pathMatch(.*)*',
      redirect: '/',
    },
  ],
});

router.beforeEach(async (to) => {
  const authStore = useAuthStore();

  if (to.name === 'login') {
    return authStore.user ? { name: 'home' } : true;
  }

  if (!to.meta.requiresAuth) {
    return true;
  }

  await authStore.restoreSession();
  if (!authStore.user) {
    return { name: 'login' };
  }

  if (to.meta.requiredRole && authStore.user.role !== to.meta.requiredRole) {
    return { name: 'home' };
  }

  return true;
});

setSessionExpiredHandler(() => {
  const authStore = useAuthStore();
  authStore.clearSession();
  if (router.currentRoute.value.name !== 'login') {
    void router.replace({ name: 'login', query: { reason: 'session-expired' } });
  }
});

export default router;
