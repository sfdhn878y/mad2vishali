
import { createRouter, createWebHistory } from 'vue-router'

import Login from '../views/Login.vue'
import Register from '../views/Register.vue'
import AdminDashboard from '../views/admin/Dashboard.vue'
import AdminCourses from '../views/admin/Courses.vue'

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

    // Check whether login is required

    if (to.meta.requiresAuth && !token) {

        return '/'

    }

    // Check whether the user has the required role

    if (to.meta.role && to.meta.role !== role) {

        return '/'

    }

    return true

})

export default router
