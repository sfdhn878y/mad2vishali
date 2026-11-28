
<template>

    <div class="min-vh-100">

        <Navbar role="Admin" />

        <div class="d-flex flex-column flex-md-row">

            <Sidebar role="Admin" />

            <main class="gradex-content">

                <h2 class="gradex-page-title">
                    Admin Dashboard
                </h2>

                <p class="text-muted mb-4">
                    Welcome, Admin! Manage your examination portal.
                </p>

                <!-- Loading Message -->
                <div v-if="loading" class="alert alert-info">
                    Loading dashboard statistics...
                </div>

                <!-- Error Message -->
                <div v-if="errorMessage" class="alert alert-danger">
                    {{ errorMessage }}

                    <button
                        class="btn btn-outline-danger btn-sm ms-3"
                        @click="loadDashboard"
                    >
                        Retry
                    </button>

                </div>

                <!-- Statistics Cards -->
                <div class="row g-3 mb-4">

                    <div
                        v-for="card in statistics"
                        :key="card.title"
                        class="col-sm-6 col-xl-4"
                    >

                        <div class="card gradex-card h-100 p-3">

                            <h6 class="text-muted">
                                {{ card.title }}
                            </h6>

                            <h2 :class="card.color">
                                {{ card.value }}
                            </h2>

                        </div>

                    </div>

                </div>

                <!-- Quick Actions -->
                <div class="card gradex-card p-4 mb-4">

                    <h5 class="mb-3">
                        Quick Actions
                    </h5>

                    <div class="row g-3">

                        <div
                            v-for="action in quickActions"
                            :key="action.path"
                            class="col-sm-6 col-xl-3"
                        >

                            <router-link
                                :to="action.path"
                                class="btn btn-gradex w-100"
                            >
                                {{ action.name }}
                            </router-link>

                        </div>

                    </div>

                </div>

                <!-- Examination Overview -->
                <div class="card gradex-card p-4">

                    <h5 class="mb-3">
                        Examination Overview
                    </h5>

                    <div class="table-responsive">

                        <table class="table gradex-table mb-0">

                            <thead>

                                <tr>
                                    <th>Category</th>
                                    <th class="text-center">Count</th>
                                </tr>

                            </thead>

                            <tbody>

                                <tr
                                    v-for="item in examOverview"
                                    :key="item.title"
                                >

                                    <td>
                                        {{ item.title }}
                                    </td>

                                    <td class="text-center">
                                        {{ item.value }}
                                    </td>

                                </tr>

                            </tbody>

                        </table>

                    </div>

                </div>

                <p class="text-muted text-center small mt-4">
                    © 2026 GradeX | Examination Management Portal
                </p>

            </main>

        </div>

    </div>

</template>


<script>

import Navbar from '../../components/Navbar.vue'
import Sidebar from '../../components/Sidebar.vue'
import api from '../../services/api.js'

export default {

    name: 'AdminDashboard',

    components: {
        Navbar,
        Sidebar
    },

    data() {

        return {

            loading: false,

            errorMessage: '',

            dashboardData: {},

            quickActions: [

                {
                    name: 'Manage Courses',
                    path: '/admin/courses'
                },

                {
                    name: 'Manage Exams',
                    path: '/admin/examinations'
                },

                {
                    name: 'Manage Examiners',
                    path: '/admin/examiners'
                },

                {
                    name: 'Manage Bookings',
                    path: '/admin/bookings'
                }

            ]

        }

    },

    computed: {

        statistics() {

            return [

                {
                    title: 'Total Courses',
                    value: this.dashboardData.total_courses ?? '—',
                    color: 'text-primary'
                },

                {
                    title: 'Total Examinations',
                    value: this.dashboardData.total_examinations ?? '—',
                    color: 'text-success'
                },

                {
                    title: 'Total Students',
                    value: this.dashboardData.total_students ?? '—',
                    color: 'text-primary'
                },

                {
                    title: 'Total Examiners',
                    value: this.dashboardData.total_examiners ?? '—',
                    color: 'text-warning'
                },

                {
                    title: 'Total Slots',
                    value: this.dashboardData.total_slots ?? '—',
                    color: 'text-info'
                },

                {
                    title: 'Total Bookings',
                    value: this.dashboardData.total_bookings ?? '—',
                    color: 'text-danger'
                }

            ]

        },

        examOverview() {

            return [

                {
                    title: 'Upcoming Examinations',
                    value: this.dashboardData.upcoming_examinations ?? '—'
                },

                {
                    title: 'Ongoing Examinations',
                    value: this.dashboardData.ongoing_examinations ?? '—'
                },

                {
                    title: 'Completed Examinations',
                    value: this.dashboardData.completed_examinations ?? '—'
                },

                {
                    title: 'Pending Evaluations',
                    value: this.dashboardData.pending_evaluations ?? '—'
                }

            ]

        }

    },

    mounted() {

        this.loadDashboard()

    },

    methods: {

        async loadDashboard() {

            this.loading = true
            this.errorMessage = ''
            this.dashboardData = {}

            try {

                const response = await api.get('/admin/dashboard')

                this.dashboardData = response.data

            }

            catch (error) {

                const status = error.response?.status

                if (status === 401 || status === 403 || status === 422) {

                    sessionStorage.removeItem('token')
                    sessionStorage.removeItem('role')

                    await this.$router.push('/')

                }

                else {

                    this.errorMessage =
                        error.response?.data?.message ||
                        'Unable to load dashboard statistics.'

                }

            }

            finally {

                this.loading = false

            }

        }

    }

}

</script>
