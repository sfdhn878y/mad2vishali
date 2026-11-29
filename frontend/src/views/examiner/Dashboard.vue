
<template>

    <div class="min-vh-100">

        <Navbar role="Examiner" />

        <div class="d-flex flex-column flex-md-row">

            <Sidebar role="Examiner" />

            <main class="gradex-content">

                <h2 class="gradex-page-title">
                    Examiner Dashboard
                </h2>

                <!-- Welcome Section -->

                <div class="card gradex-card p-4 mb-4">

                    <h4>
                        Welcome, {{ examiner.name || 'Examiner' }}
                    </h4>

                    <p class="text-muted mb-1">
                        {{ examiner.department || '' }}
                    </p>

                    <p class="text-muted mb-0">
                        Manage your assigned examinations,
                        examination slots and student evaluations.
                    </p>

                </div>

                <!-- Loading Message -->

                <div
                    v-if="loading"
                    class="alert alert-info"
                >
                    Loading dashboard information...
                </div>

                <!-- Error Message -->

                <div
                    v-if="errorMessage"
                    class="alert alert-danger"
                >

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
                        v-for="stat in statistics"
                        :key="stat.title"
                        class="col-sm-6 col-lg-4"
                    >

                        <div class="card gradex-card p-4 h-100">

                            <p class="text-muted mb-2">
                                {{ stat.title }}
                            </p>

                            <h3
                                class="mb-0"
                                :class="stat.color"
                            >
                                {{ stat.value }}
                            </h3>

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
                            :key="action.title"
                            class="col-sm-6 col-lg-3"
                        >

                            <button
                                class="btn btn-gradex w-100 py-3"
                                @click="navigateTo(action.path)"
                            >
                                {{ action.title }}
                            </button>

                        </div>

                    </div>

                </div>

                <!-- Examination Overview -->

                <div class="card gradex-card p-4 mb-4">

                    <h5 class="mb-3">
                        Examination Overview
                    </h5>

                    <div class="table-responsive">

                        <table class="table table-hover mb-0">

                            <thead class="gradex-table">

                                <tr>
                                    <th>Category</th>
                                    <th class="text-end">Count</th>
                                </tr>

                            </thead>

                            <tbody>

                                <tr
                                    v-for="item in examOverview"
                                    :key="item.title"
                                >

                                    <td>{{ item.title }}</td>

                                    <td class="text-end fw-bold">
                                        {{ item.value }}
                                    </td>

                                </tr>

                            </tbody>

                        </table>

                    </div>

                </div>

                <!-- Upcoming Examinations -->

                <div class="card gradex-card p-4 mb-4">

                    <h5 class="mb-3">
                        Upcoming Examinations
                    </h5>

                    <div
                        v-if="loading"
                        class="text-center text-muted py-3"
                    >
                        Loading examinations...
                    </div>

                    <div
                        v-else-if="errorMessage"
                        class="text-center text-muted py-3"
                    >
                        Examination details are unavailable.
                    </div>

                    <div
                        v-else-if="upcomingExams.length === 0"
                        class="text-center text-muted py-3"
                    >
                        No upcoming active examinations.
                    </div>

                    <div v-else class="table-responsive">

                        <table class="table gradex-table table-hover">

                            <thead>

                                <tr>
                                    <th>Examination</th>
                                    <th>Course</th>
                                    <th>Type</th>
                                    <th>Start Date</th>
                                    <th>End Date</th>
                                    <th>Duration</th>
                                    <th>Max Marks</th>
                                    <th>Status</th>
                                </tr>

                            </thead>

                            <tbody>

                                <tr
                                    v-for="exam in upcomingExams"
                                    :key="exam.id"
                                >

                                    <td>{{ exam.exam_name }}</td>

                                    <td>{{ exam.course_name }}</td>

                                    <td>{{ exam.exam_type }}</td>

                                    <td>{{ exam.exam_start_date }}</td>

                                    <td>{{ exam.exam_end_date }}</td>

                                    <td>{{ exam.duration }} min</td>

                                    <td>{{ exam.max_marks }}</td>

                                    <td>

                                        <span class="badge bg-success">
                                            {{ exam.status }}
                                        </span>

                                    </td>

                                </tr>

                            </tbody>

                        </table>

                    </div>

                </div>

                <!-- Examiner Information -->

                <div class="card gradex-card p-4">

                    <h5 class="mb-3">
                        Examiner Information
                    </h5>

                    <div class="row g-3">

                        <div class="col-md-6">

                            <strong>Name</strong>

                            <p class="text-muted">
                                {{ examiner.name || '—' }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <strong>Email</strong>

                            <p class="text-muted">
                                {{ examiner.email || '—' }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <strong>Department</strong>

                            <p class="text-muted">
                                {{ examiner.department || '—' }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <strong>Phone Number</strong>

                            <p class="text-muted">
                                {{ examiner.phone || '—' }}
                            </p>

                        </div>

                    </div>

                </div>

                <!-- Footer -->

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

    name: 'ExaminerDashboard',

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
                    title: 'View Examinations',
                    path: '/examiner/examinations'
                },

                {
                    title: 'Manage Slots',
                    path: '/examiner/slots'
                },

                {
                    title: 'Booked Students',
                    path: '/examiner/students'
                },

                {
                    title: 'Evaluate Students',
                    path: '/examiner/evaluations'
                }

            ]

        }

    },

    computed: {

        // Examiner Information

        examiner() {

            return this.dashboardData.examiner || {}

        },


        // Upcoming Examination Records

        upcomingExams() {

            return this.dashboardData.upcoming_exam_details || []

        },


        // Dashboard Statistics

        statistics() {

            return [

                {
                    title: 'Assigned Examinations',

                    value:
                        this.dashboardData.total_examinations ?? '—',

                    color: 'text-primary'
                },

                {
                    title: 'Created Slots',

                    value:
                        this.dashboardData.total_slots ?? '—',

                    color: 'text-success'
                },

                {
                    title: 'Booked Students',

                    value:
                        this.dashboardData.total_booked_students ?? '—',

                    color: 'text-primary'
                },

                {
                    title: 'Pending Evaluations',

                    value:
                        this.dashboardData.pending_evaluations ?? '—',

                    color: 'text-danger'
                },

                {
                    title: 'Upcoming Examinations',

                    value:
                        this.dashboardData.upcoming_examinations ?? '—',

                    color: 'text-warning'
                },

                {
                    title: 'Completed Evaluations',

                    value:
                        this.dashboardData.completed_evaluations ?? '—',

                    color: 'text-success'
                }

            ]

        },


        // Examination Overview

        examOverview() {

            return [

                {
                    title: 'Upcoming Examinations',

                    value:
                        this.dashboardData.upcoming_examinations ?? '—'
                },

                {
                    title: 'Ongoing Examinations',

                    value:
                        this.dashboardData.ongoing_examinations ?? '—'
                },

                {
                    title: 'Completed Examinations',

                    value:
                        this.dashboardData.completed_examinations ?? '—'
                },

                {
                    title: 'Pending Evaluations',

                    value:
                        this.dashboardData.pending_evaluations ?? '—'
                }

            ]

        }

    },


    mounted() {

        this.loadDashboard()

    },


    methods: {

        // Retrieve Dashboard Data

        async loadDashboard() {

            this.loading = true

            this.errorMessage = ''

            this.dashboardData = {}

            try {

                const response = await api.get(
                    '/examiner/dashboard'
                )

                this.dashboardData = response.data

            }

            catch (error) {

                const status = error.response?.status

                if (
                    status === 401 ||
                    status === 403 ||
                    status === 422
                ) {

                    sessionStorage.removeItem('token')

                    sessionStorage.removeItem('role')

                    this.$router.push('/')

                    return

                }

                this.errorMessage =

                    error.response?.data?.message ||

                    'Unable to load examiner dashboard.'

            }

            finally {

                this.loading = false

            }

        },


        // Navigate to Examiner Modules

        navigateTo(path) {

            const route = this.$router.resolve(path)

            if (route.matched.length === 0) {

                window.alert(
                    'This module will be available in an upcoming milestone.'
                )

                return

            }

            this.$router.push(path)

        }

    }

}

</script>
