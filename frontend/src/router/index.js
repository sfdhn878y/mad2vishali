
import { createRouter, createWebHistory } from 'vue-router'

import Login from '../views/Login.vue'
import Register from '../views/Register.vue'
import AdminDashboard from '../views/admin/Dashboard.vue'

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
        component: AdminDashboard
    }

]

const router = createRouter({
    history: createWebHistory(),
    routes: routes
})

export default router
