
import { createRouter, createWebHistory } from 'vue-router'

import Login from '../views/Login.vue'
import Register from '../views/Register.vue'

// Admin Pages

import AdminDashboard from '../views/admin/Dashboard.vue'
import AdminCourses from '../views/admin/Courses.vue'
import AdminExaminers from '../views/admin/Examiners.vue'
import AdminExaminations from '../views/admin/Examinations.vue'
import AdminRubrics from '../views/admin/Rubrics.vue'
import AdminStudents from '../views/admin/Students.vue'
import AdminSlots from '../views/admin/Slots.vue'
import AdminBookings from '../views/admin/Bookings.vue'
import AdminResults from '../views/admin/Results.vue'
import AdminReports from '../views/admin/Reports.vue'

// Examiner Pages

import ExaminerDashboard from '../views/examiner/Dashboard.vue'
import ExaminerAssignedExams from '../views/examiner/AssignedExams.vue'
import ExaminerManageSlots from '../views/examiner/ManageSlots.vue'
import ExaminerBookedStudents from '../views/examiner/BookedStudents.vue'
import ExaminerEvaluation from '../views/examiner/Evaluation.vue'
import ExaminerHistory from '../views/examiner/History.vue'
import ExaminerProfile from '../views/examiner/Profile.vue'

// Student Pages

import StudentDashboard from '../views/student/Dashboard.vue'
import StudentExaminations from '../views/student/Examinations.vue'
import StudentExamDetails from '../views/student/ExamDetails.vue'
import StudentMyBookings from '../views/student/MyBookings.vue'
import StudentResults from '../views/student/Results.vue'
import StudentHistory from '../views/student/History.vue'
import StudentNotifications from '../views/student/Notifications.vue'
import StudentProfile from '../views/student/Profile.vue'
const routes = [

    // Authentication Routes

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

    // Admin Routes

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
    },

    {
        path: '/admin/students',
        name: 'AdminStudents',
        component: AdminStudents,
        meta: {
            requiresAuth: true,
            role: 'admin'
        }
    },
    {
    path: '/admin/slots',
    name: 'AdminSlots',
    component: AdminSlots,
    meta: {
        requiresAuth: true,
        role: 'admin'
    }
},
{
    path: '/admin/bookings',
    name: 'AdminBookings',
    component: AdminBookings,
    meta: {
        requiresAuth: true,
        role: 'admin'
    }
},
{
    path: '/admin/results',
    name: 'AdminResults',
    component: AdminResults,
    meta: {
        requiresAuth: true,
        role: 'admin'
    }
},
{
    path: '/admin/reports',
    name: 'AdminReports',
    component: AdminReports,
    meta: {
        requiresAuth: true,
        role: 'admin'
    }
},

    // Examiner Routes

    {
        path: '/examiner/dashboard',
        name: 'ExaminerDashboard',
        component: ExaminerDashboard,
        meta: {
            requiresAuth: true,
            role: 'examiner'
        }
    },

{
    path: '/examiner/examinations',
    name: 'ExaminerAssignedExams',
    component: ExaminerAssignedExams,
    meta: {
        requiresAuth: true,
        role: 'examiner'
    }
},

{
    path: '/examiner/slots',
    name: 'ExaminerManageSlots',
    component: ExaminerManageSlots,
    meta: {
        requiresAuth: true,
        role: 'examiner'
    }
},

{
    path: '/examiner/students',
    name: 'ExaminerBookedStudents',
    component: ExaminerBookedStudents,
    meta: {
        requiresAuth: true,
        role: 'examiner'
    }
},

{
    path: '/examiner/evaluations',
    name: 'ExaminerEvaluation',
    component: ExaminerEvaluation,
    meta: {
        requiresAuth: true,
        role: 'examiner'
    }
},

{
    path: '/examiner/history',
    name: 'ExaminerHistory',
    component: ExaminerHistory,
    meta: {
        requiresAuth: true,
        role: 'examiner'
    }
},

{
    path: '/examiner/profile',
    name: 'ExaminerProfile',
    component: ExaminerProfile,
    meta: {
        requiresAuth: true,
        role: 'examiner'
    }
},

{
    path: '/student/dashboard',
    name: 'StudentDashboard',
    component: StudentDashboard,
    meta: {
        requiresAuth: true,
        role: 'student'
    }
},
{
    path: '/student/examinations',
    name: 'StudentExaminations',
    component: StudentExaminations,
    meta: {
        requiresAuth: true,
        role: 'student'
    }
},
{
    path: '/student/examinations/:examId',
    name: 'StudentExamDetails',
    component: StudentExamDetails,
    meta: {
        requiresAuth: true,
        role: 'student'
    }
},
{
    path: '/student/bookings',
    name: 'StudentMyBookings',
    component: StudentMyBookings,
    meta: {
        requiresAuth: true,
        role: 'student'
    }
},
{
    path: '/student/results',
    name: 'StudentResults',
    component: StudentResults,
    meta: {
        requiresAuth: true,
        role: 'student'
    }
},
{
    path: '/student/history',
    name: 'StudentHistory',
    component: StudentHistory,
    meta: {
        requiresAuth: true,
        role: 'student'
    }
},
{
    path: '/student/notifications',
    name: 'StudentNotifications',
    component: StudentNotifications,
    meta: {
        requiresAuth: true,
        role: 'student'
    }
},
{
    path: '/student/profile',
    name: 'StudentProfile',
    component: StudentProfile,
    meta: {
        requiresAuth: true,
        role: 'student'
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
