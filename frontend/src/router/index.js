
import { createRouter, createWebHistory } from 'vue-router'

import Login from '../views/Login.vue'
import Register from '../views/Register.vue'

import AdminDashboard from '../views/admin/Dashboard.vue'
import AdminCourses from '../views/admin/Courses.vue'
import AdminExaminers from '../views/admin/Examiners.vue'
import AdminExaminations from '../views/admin/Examinations.vue'
import AdminRubrics from '../views/admin/Rubrics.vue'

const routes = [

    {
        path: '/',
        name: 'Login',
        component: Login
    },

    {
        path: '/register',
        name: 'Register',
        component: Register
    },

    {
        path: '/admin/dashboard',
        name: 'AdminDashboard',
        component: AdminDashboard,
        meta: {
            requiresAuth: true,
            role: 'admin'
        }
    },

    {
        path: '/admin/courses',
        name: 'AdminCourses',
        component: AdminCourses,
        meta: {
            requiresAuth: true,
            role: 'admin'
        }
    },

    {
        path: '/admin/examiners',
        name: 'AdminExaminers',
        component: AdminExaminers,
        meta: {
            requiresAuth: true,
            role: 'admin'
        }
    },

    {
        path: '/admin/examinations',
        name: 'AdminExaminations',
        component: AdminExaminations,
        meta: {
            requiresAuth: true,
            role: 'admin'
        }
    },

    {
        path: '/admin/rubrics',
        name: 'AdminRubrics',
        component: AdminRubrics,
        meta: {
            requiresAuth: true,
            role: 'admin'
        }
    }

]

const router = createRouter({
    history: createWebHistory(),
    routes: routes
})

// Navigation Guard

router.beforeEach((to, from) => {

    const token = sessionStorage.getItem('token')
    const role = sessionStorage.getItem('role')

    if (to.meta.requiresAuth && !token) {

        return '/'

    }

    if (to.meta.role && to.meta.role !== role) {

        return '/'

    }

    return true

})

export default router
