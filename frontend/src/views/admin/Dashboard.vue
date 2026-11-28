
<template>

    <div class="min-vh-100">

        <!-- Reusable Navigation Bar -->
        <Navbar role="Admin" />

        <div class="d-flex flex-column flex-md-row">

            <!-- Reusable Sidebar -->
            <Sidebar role="Admin" />

            <!-- Main Content -->
            <main class="gradex-content">

                <h2 class="gradex-page-title">
                    Admin Dashboard
                </h2>

                <p class="text-muted mb-4">
                    Welcome, Admin! Manage your examination portal.
                </p>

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
                                    <th class="text-center">
                                        Count
                                    </th>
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
export default {

    name: 'AdminDashboard',

    components: {
        Navbar,
        Sidebar
    },

    data() {

        return {

            statistics: [
                {
                    title: 'Total Courses',
                    value: 0,
                    color: 'text-primary'
                },
                {
                    title: 'Total Examinations',
                    value: 0,
                    color: 'text-success'
                },
                {
                    title: 'Total Students',
                    value: 0,
                    color: 'text-primary'
                },
                {
                    title: 'Total Examiners',
                    value: 0,
                    color: 'text-warning'
                },
                {
                    title: 'Total Slots',
                    value: 0,
                    color: 'text-info'
                },
                {
                    title: 'Total Bookings',
                    value: 0,
                    color: 'text-danger'
                }
            ],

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
            ],

            examOverview: [
                {
                    title: 'Upcoming Examinations',
                    value: 0
                },
                {
                    title: 'Ongoing Examinations',
                    value: 0
                },
                {
                    title: 'Completed Examinations',
                    value: 0
                },
                {
                    title: 'Pending Evaluations',
                    value: 0
                }
            ]

        }

    }

}
</script>
