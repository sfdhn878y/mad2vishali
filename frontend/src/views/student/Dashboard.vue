
<template>

    <div class="min-vh-100">

        <Navbar role="Student" />

        <div class="d-flex flex-column flex-md-row">

            <Sidebar role="Student" />

            <main class="gradex-content">

                <h2 class="gradex-page-title">
                    Student Dashboard
                </h2>

                <p class="text-muted mb-4">
                    Manage your examinations, bookings and academic results.
                </p>

                <!-- Error Message -->

                <div
                    v-if="errorMessage"
                    class="alert alert-danger"
                >
                    {{ errorMessage }}
                </div>

                <!-- Information Message -->

                <div
                    v-if="infoMessage"
                    class="alert alert-info alert-dismissible"
                >

                    {{ infoMessage }}

                    <button
                        type="button"
                        class="btn-close"
                        @click="infoMessage = ''"
                    ></button>

                </div>

                <!-- Loading State -->

                <div
                    v-if="loading"
                    class="alert alert-info"
                >
                    Loading student dashboard...
                </div>

                <!-- Loading Failure -->

                <div
                    v-if="loadFailed && !loading"
                    class="card gradex-card p-4 text-center"
                >

                    <p class="text-muted">
                        Unable to retrieve dashboard information.
                    </p>

                    <button
                        class="btn btn-gradex"
                        @click="loadDashboard"
                    >
                        Retry
                    </button>

                </div>

                <div v-if="dashboard && !loading && !loadFailed">

                    <div class="d-flex justify-content-end mb-3">

                        <button
                            class="btn btn-gradex"
                            :disabled="exportRequesting"
                            @click="exportHistory"
                        >
                            Export Examination History (CSV)
                        </button>

                    </div>

                    <!-- Welcome Banner -->

                    <div
                        class="rounded p-4 mb-4 text-white"
                        style="background-color: #142c4c"
                    >

                        <div class="d-flex flex-wrap
                                    justify-content-between
                                    align-items-center gap-3">

                            <div>

                                <h3 class="mb-2">
                                    Welcome, {{ dashboard.student.name }}!
                                </h3>

                                <p class="mb-2">
                                    Student ID: {{ dashboard.student.id }}
                                </p>

                                <p class="mb-0 text-white-50">
                                    View examinations, manage your bookings
                                    and track your academic performance.
                                </p>

                            </div>

                            <button
                                class="btn btn-outline-light"
                                @click="loadDashboard"
                            >
                                Refresh Dashboard
                            </button>

                        </div>

                    </div>

                    <!-- Dashboard Statistics -->

                    <div class="row g-3 mb-4">

                        <div
                            v-for="stat in statisticsCards"
                            :key="stat.title"
                            class="col-sm-6 col-xl-4"
                        >

                            <div class="card gradex-card p-4 h-100">

                                <p class="text-muted mb-2">
                                    {{ stat.title }}
                                </p>

                                <h2
                                    class="mb-0"
                                    :class="stat.color"
                                >
                                    {{ stat.value }}
                                </h2>

                                <small class="text-muted mt-2">
                                    {{ stat.description }}
                                </small>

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

                                <button
                                    class="btn btn-outline-primary
                                           w-100 h-100 p-3"
                                    @click="navigateTo(
                                        action.path,
                                        action.title
                                    )"
                                >

                                    <div class="fw-semibold">
                                        {{ action.title }}
                                    </div>

                                    <small>
                                        {{ action.description }}
                                    </small>

                                </button>

                            </div>

                        </div>

                    </div>

                    <!-- Booking Status Overview -->

                    <div class="card gradex-card p-4 mb-4">

                        <h5 class="mb-3">
                            Booking Status Overview
                        </h5>

                        <div class="row g-3">

                            <div
                                v-for="item in bookingStatistics"
                                :key="item.title"
                                class="col-sm-6 col-lg-4"
                            >

                                <div class="border rounded p-3 h-100">

                                    <small class="text-muted">
                                        {{ item.title }}
                                    </small>

                                    <h4
                                        class="mt-2 mb-0"
                                        :class="item.color"
                                    >
                                        {{ item.value }}
                                    </h4>

                                </div>

                            </div>

                        </div>

                    </div>

                    <!-- Upcoming Examinations -->

                    <div class="card gradex-card p-4 mb-4">

                        <div class="d-flex flex-wrap
                                    justify-content-between
                                    align-items-center gap-2 mb-3">

                            <h5 class="mb-0">
                                Upcoming Examinations
                            </h5>

                            <button
                                class="btn btn-outline-primary btn-sm"
                                @click="navigateTo(
                                    '/student/bookings',
                                    'My Bookings'
                                )"
                            >
                                View All Bookings
                            </button>

                        </div>

                        <div
                            v-if="dashboard.upcoming_booking_details.length"
                            class="table-responsive"
                        >

                            <table class="table gradex-table align-middle">

                                <thead>

                                    <tr>

                                        <th>Examination</th>

                                        <th>Date</th>

                                        <th>Time (IST)</th>

                                        <th>Examiner</th>

                                        <th>Status</th>

                                        <th>Meeting</th>

                                    </tr>

                                </thead>

                                <tbody>

                                    <tr
                                        v-for="booking
                                            in dashboard.upcoming_booking_details"
                                        :key="booking.id"
                                    >

                                        <td>

                                            <div class="fw-semibold">
                                                {{ booking.exam_name }}
                                            </div>

                                            <small class="text-muted">
                                                {{ booking.course_code }}
                                                -
                                                {{ booking.course_name }}
                                            </small>

                                        </td>

                                        <td>
                                            {{ formatDate(booking.slot_date) }}
                                        </td>

                                        <td>

                                            {{ formatTime(booking.slot_time) }}

                                            -

                                            {{ formatTime(booking.end_time) }}

                                        </td>

                                        <td>
                                            {{ booking.examiner_name }}
                                        </td>

                                        <td>

                                            <span class="badge bg-primary">
                                                Upcoming
                                            </span>

                                        </td>

                                        <td>

                                            <a
                                                v-if="safeMeetingLink(
                                                    booking.meeting_link
                                                )"
                                                :href="safeMeetingLink(
                                                    booking.meeting_link
                                                )"
                                                target="_blank"
                                                rel="noopener noreferrer"
                                                class="btn btn-outline-success
                                                       btn-sm"
                                            >
                                                Open Link
                                            </a>

                                            <span
                                                v-else
                                                class="text-muted small"
                                            >
                                                Not Available
                                            </span>

                                        </td>

                                    </tr>

                                </tbody>

                            </table>

                        </div>

                        <div
                            v-else
                            class="text-center text-muted py-4"
                        >

                            <h6>No upcoming bookings</h6>

                            <p class="mb-0">
                                Your upcoming examination schedules
                                will appear here.
                            </p>

                        </div>

                    </div>

                    <!-- Available Examinations -->

                    <div class="card gradex-card p-4 mb-4">

                        <div class="d-flex flex-wrap
                                    justify-content-between
                                    align-items-center gap-2 mb-3">

                            <h5 class="mb-0">
                                Available Examinations
                            </h5>

                            <button
                                class="btn btn-outline-primary btn-sm"
                                @click="navigateTo(
                                    '/student/examinations',
                                    'Available Examinations'
                                )"
                            >
                                Browse All
                            </button>

                        </div>

                        <div
                            v-if="dashboard.available_exam_details.length"
                            class="row g-3"
                        >

                            <div
                                v-for="exam
                                    in dashboard.available_exam_details"
                                :key="exam.id"
                                class="col-md-6"
                            >

                                <div class="border rounded p-3 h-100">

                                    <div class="d-flex flex-wrap
                                                justify-content-between
                                                gap-2 mb-2">

                                        <h6 class="mb-0">
                                            {{ exam.exam_name }}
                                        </h6>

                                        <span class="badge bg-success">
                                            Booking Open
                                        </span>

                                    </div>

                                    <p class="text-muted small">

                                        {{ exam.course_code }}

                                        -

                                        {{ exam.course_name }}

                                    </p>

                                    <p class="small mb-2">

                                        <strong>Examination Type:</strong>

                                        {{ exam.exam_type }}

                                    </p>

                                    <p class="small mb-2">

                                        <strong>Duration:</strong>

                                        {{ exam.duration }} minutes

                                    </p>

                                    <p class="small mb-2">

                                        <strong>Maximum Marks:</strong>

                                        {{ exam.max_marks }}

                                    </p>

                                    <p class="small mb-2">

                                        <strong>Examination Period:</strong>

                                        {{ formatDate(exam.exam_start_date) }}

                                        to

                                        {{ formatDate(exam.exam_end_date) }}

                                    </p>

                                    <p class="small mb-2">

                                        <strong>Booking Deadline (IST):</strong>

                                        {{ formatLocalDateTime(
                                            exam.booking_end_time
                                        ) }}

                                    </p>

                                    <p class="text-success fw-semibold small">

                                        {{ exam.available_slots }}

                                        available slot(s)

                                    </p>

                                    <button
                                        class="btn btn-gradex btn-sm"
                                        @click="viewExamination(exam.id)"
                                    >
                                        View Examination
                                    </button>

                                </div>

                            </div>

                        </div>

                        <div
                            v-else
                            class="text-center text-muted py-4"
                        >

                            <h6>
                                No examinations currently available
                            </h6>

                            <p class="mb-0">
                                Examinations with open booking periods
                                and available slots will appear here.
                            </p>

                        </div>

                    </div>

                    <!-- Evaluation Overview -->

                    <div class="card gradex-card p-4 mb-4">

                        <h5 class="mb-3">
                            Evaluation Overview
                        </h5>

                        <div class="row g-3">

                            <div class="col-md-4">

                                <div class="border rounded p-3">

                                    <small class="text-muted">
                                        Pending Evaluations
                                    </small>

                                    <h4 class="text-warning mt-2 mb-0">
                                        {{ dashboard.pending_evaluations }}
                                    </h4>

                                </div>

                            </div>

                            <div class="col-md-4">

                                <div class="border rounded p-3">

                                    <small class="text-muted">
                                        Awaiting Publication
                                    </small>

                                    <h4 class="text-primary mt-2 mb-0">
                                        {{ dashboard.unpublished_evaluations }}
                                    </h4>

                                </div>

                            </div>

                            <div class="col-md-4">

                                <div class="border rounded p-3">

                                    <small class="text-muted">
                                        Published Results
                                    </small>

                                    <h4 class="text-success mt-2 mb-0">
                                        {{ dashboard.published_results }}
                                    </h4>

                                </div>

                            </div>

                        </div>

                    </div>

                    <!-- Recent Results -->

                    <div class="card gradex-card p-4 mb-4">

                        <div class="d-flex flex-wrap
                                    justify-content-between
                                    align-items-center gap-2 mb-3">

                            <h5 class="mb-0">
                                Recent Results
                            </h5>

                            <button
                                class="btn btn-outline-primary btn-sm"
                                @click="navigateTo(
                                    '/student/results',
                                    'Results'
                                )"
                            >
                                View All Results
                            </button>

                        </div>

                        <div
                            v-if="dashboard.recent_result_details.length"
                            class="table-responsive"
                        >

                            <table class="table gradex-table align-middle">

                                <thead>

                                    <tr>

                                        <th>Examination</th>

                                        <th>Exam Date</th>

                                        <th>Marks</th>

                                        <th>Percentage</th>

                                        <th>Status</th>

                                    </tr>

                                </thead>

                                <tbody>

                                    <tr
                                        v-for="result
                                            in dashboard.recent_result_details"
                                        :key="result.booking_id"
                                    >

                                        <td>
                                            {{ result.exam_name }}
                                        </td>

                                        <td>
                                            {{ formatDate(result.exam_date) }}
                                        </td>

                                        <td class="fw-semibold">

                                            {{ result.total_marks }}

                                            /

                                            {{ result.max_marks }}

                                        </td>

                                        <td class="text-success fw-semibold">
                                            {{ formatPercentage(
                                                result.percentage
                                            ) }}
                                        </td>

                                        <td>

                                            <span class="badge bg-success">
                                                Published
                                            </span>

                                        </td>

                                    </tr>

                                </tbody>

                            </table>

                        </div>

                        <div
                            v-else
                            class="text-center text-muted py-4"
                        >

                            <h6>No published results</h6>

                            <p class="mb-0">
                                Your marks will appear after the
                                administrator publishes the results.
                            </p>

                        </div>

                    </div>

                    <!-- Recent Notifications -->

                    <div class="card gradex-card p-4 mb-4">

                        <div class="d-flex flex-wrap
                                    justify-content-between
                                    align-items-center gap-2 mb-3">

                            <div class="d-flex align-items-center gap-2">

                                <h5 class="mb-0">
                                    Recent Notifications
                                </h5>

                                <span
                                    v-if="dashboard.unread_notifications > 0"
                                    class="badge bg-danger"
                                >
                                    {{ dashboard.unread_notifications }} unread
                                </span>

                            </div>

                            <button
                                class="btn btn-outline-primary btn-sm"
                                @click="navigateTo(
                                    '/student/notifications',
                                    'Notifications'
                                )"
                            >
                                View All
                            </button>

                        </div>

                        <div v-if="dashboard.recent_notifications.length">

                            <div
                                v-for="notification
                                    in dashboard.recent_notifications"
                                :key="notification.id"
                                class="border rounded p-3 mb-2"
                                :class="{
                                    'bg-light': !notification.is_read
                                }"
                            >

                                <div class="d-flex
                                            justify-content-between
                                            align-items-start gap-2">

                                    <p
                                        class="mb-2"
                                        :class="{
                                            'fw-semibold':
                                                !notification.is_read
                                        }"
                                    >
                                        {{ notification.message }}
                                    </p>

                                    <span
                                        v-if="!notification.is_read"
                                        class="badge bg-primary"
                                    >
                                        New
                                    </span>

                                </div>

                                <small class="text-muted">
                                    {{ formatTimestamp(
                                        notification.created_at
                                    ) }}
                                </small>

                            </div>

                        </div>

                        <div
                            v-else
                            class="text-center text-muted py-4"
                        >

                            <h6>No notifications</h6>

                            <p class="mb-0">
                                Examination reminders and important
                                updates will appear here.
                            </p>

                        </div>

                    </div>

                    <!-- Student Profile Summary -->

                    <div class="card gradex-card p-4 mb-4">

                        <div class="d-flex flex-wrap
                                    justify-content-between
                                    align-items-center gap-2 mb-3">

                            <h5 class="mb-0">
                                My Profile
                            </h5>

                            <button
                                class="btn btn-outline-primary btn-sm"
                                @click="navigateTo(
                                    '/student/profile',
                                    'My Profile'
                                )"
                            >
                                Manage Profile
                            </button>

                        </div>

                        <div class="row g-3">

                            <div class="col-md-6">

                                <small class="text-muted">
                                    Full Name
                                </small>

                                <p class="fw-semibold mb-0">
                                    {{ dashboard.student.name }}
                                </p>

                            </div>

                            <div class="col-md-6">

                                <small class="text-muted">
                                    Email Address
                                </small>

                                <p class="mb-0">
                                    {{ dashboard.student.email }}
                                </p>

                            </div>

                            <div class="col-md-6">

                                <small class="text-muted">
                                    Phone Number
                                </small>

                                <p class="mb-0">
                                    {{ dashboard.student.phone || '-' }}
                                </p>

                            </div>

                            <div class="col-md-6">

                                <small class="text-muted">
                                    Account Status
                                </small>

                                <p class="mb-0">

                                    <span class="badge bg-success">
                                        Active
                                    </span>

                                </p>

                            </div>

                        </div>

                    </div>

                </div>

                <!-- Footer -->

              
            </main>

        </div>

    </div>

</template>


<script>

import Navbar from '../../components/Navbar.vue'
import Sidebar from '../../components/Sidebar.vue'
import api from '../../services/api.js'

export default {

    name: 'StudentDashboard',

    components: {
        Navbar,
        Sidebar
    },

    data() {

        return {

            dashboard: null,

            loading: false,

            loadFailed: false,

            errorMessage: '',

            infoMessage: '',

            exportRequesting: false

        }

    },

    computed: {

        // Main Dashboard Statistics

        statisticsCards() {

            if (!this.dashboard) {

                return []

            }

            return [

                {
                    title: 'Available Examinations',
                    value: this.dashboard.available_examinations,
                    color: 'text-primary',
                    description: 'Examinations open for your booking'
                },

                {
                    title: 'Available Slots',
                    value: this.dashboard.available_slots,
                    color: 'text-primary',
                    description: 'Bookable examination time slots'
                },

                {
                    title: 'Upcoming Bookings',
                    value: this.dashboard.upcoming_bookings,
                    color: 'text-warning',
                    description: 'Scheduled future examinations'
                },

                {
                    title: 'Total Bookings',
                    value: this.dashboard.total_bookings,
                    color: 'text-dark',
                    description: 'All examination booking records'
                },

                {
                    title: 'Completed Examinations',
                    value: this.dashboard.completed_bookings,
                    color: 'text-success',
                    description: 'Examinations marked as completed'
                },

                {
                    title: 'Published Results',
                    value: this.dashboard.published_results,
                    color: 'text-success',
                    description: 'Results available for viewing'
                }

            ]

        },


        // Booking Status Statistics

        bookingStatistics() {

            if (!this.dashboard) {

                return []

            }

            return [

                {
                    title: 'Active Bookings',
                    value: this.dashboard.active_bookings,
                    color: 'text-primary'
                },

                {
                    title: 'Upcoming',
                    value: this.dashboard.upcoming_bookings,
                    color: 'text-primary'
                },

                {
                    title: 'Ongoing',
                    value: this.dashboard.ongoing_bookings,
                    color: 'text-warning'
                },

                {
                    title: 'Awaiting Completion',
                    value: this.dashboard.awaiting_completion,
                    color: 'text-warning'
                },

                {
                    title: 'Completed',
                    value: this.dashboard.completed_bookings,
                    color: 'text-success'
                },

                {
                    title: 'Cancelled',
                    value: this.dashboard.cancelled_bookings,
                    color: 'text-danger'
                }

            ]

        },


        // Quick Action Navigation

        quickActions() {

            return [

                {
                    title: 'Browse Examinations',
                    description: 'Find available examinations',
                    path: '/student/examinations'
                },

                {
                    title: 'My Bookings',
                    description: 'Manage examination bookings',
                    path: '/student/bookings'
                },

                {
                    title: 'View Results',
                    description: 'Check marks and feedback',
                    path: '/student/results'
                },

                {
                    title: 'My Profile',
                    description: 'Manage personal information',
                    path: '/student/profile'
                }

            ]

        }

    },

    mounted() {

        this.loadDashboard()

    },

    methods: {

        // Retrieve Student Dashboard

        async exportHistory() {

            this.exportRequesting = true

            this.errorMessage = ''

            try {

                const response = await api.post('/student/exports', {})

                this.infoMessage = response.data.message

            }

            catch (error) {

                this.errorMessage =
                    error.response?.data?.message ||
                    'Unable to request the CSV export.'

            }

            finally {

                this.exportRequesting = false

            }

        },

        async loadDashboard() {

            if (this.loading) {

                return

            }

            this.loading = true

            this.loadFailed = false

            this.errorMessage = ''

            this.infoMessage = ''

            try {

                const response = await api.get(

                    '/student/dashboard'

                )

                this.dashboard = response.data

            }

            catch (error) {

                this.dashboard = null

                this.loadFailed = true

                const status = error.response?.status

                if (

                    status === 401 ||

                    status === 403 ||

                    status === 422

                ) {

                    sessionStorage.removeItem('token')

                    sessionStorage.removeItem('role')

                    this.$router.replace('/')

                    return

                }

                this.errorMessage =

                    error.response?.data?.message ||

                    'Unable to retrieve student dashboard.'

            }

            finally {

                this.loading = false

            }

        },


        // Navigate to Student Modules

        navigateTo(path, moduleName) {

            this.infoMessage = ''

            const route = this.$router.resolve(path)

            if (route.matched.length === 0) {

                this.infoMessage =

                    `${moduleName} will be available in an upcoming milestone.`

                window.scrollTo({

                    top: 0,

                    behavior: 'smooth'

                })

                return

            }

            this.$router.push(path)

        },


        // View Individual Examination

        viewExamination(examId) {

            const path = `/student/examinations/${examId}`

            const route = this.$router.resolve(path)

            if (route.matched.length === 0) {

                this.infoMessage =

                    'Examination details and slot booking ' +

                    'will be available in an upcoming milestone.'

                window.scrollTo({

                    top: 0,

                    behavior: 'smooth'

                })

                return

            }

            this.$router.push(path)

        },


        // Validate Meeting Link

        safeMeetingLink(value) {

            if (!value) {

                return ''

            }

            try {

                const url = new URL(value)

                if (

                    url.protocol === 'https:' ||

                    url.protocol === 'http:'

                ) {

                    return url.href

                }

                return ''

            }

            catch {

                return ''

            }

        },


        // Format Examination Date

        formatDate(value) {

            if (!value) {

                return '-'

            }

            const [year, month, day] = value.split('-')

            return `${day}/${month}/${year}`

        },


        // Format Examination Time

        formatTime(value) {

            return value ? value.substring(0, 5) : '-'

        },


        // Format Local IST Date and Time

        formatLocalDateTime(value) {

            if (!value) {

                return '-'

            }

            const [datePart, timePart] = value.split('T')

            return (

                this.formatDate(datePart) +

                ' ' +

                this.formatTime(timePart)

            )

        },


        // Format Percentage

        formatPercentage(value) {

            if (value === null || value === undefined) {

                return '-'

            }

            const percentage = Number(value)

            return Number.isFinite(percentage)

                ? `${percentage.toFixed(2)}%`

                : '-'

        },


        // Convert UTC Notification Timestamp to IST

        formatTimestamp(value) {

            if (!value) {

                return '-'

            }

            const utcValue =

                /(?:Z|[+-]\d{2}:\d{2})$/i.test(value)

                    ? value

                    : `${value}Z`

            const timestamp = new Date(utcValue)

            if (Number.isNaN(timestamp.getTime())) {

                return '-'

            }

            return timestamp.toLocaleString('en-IN', {

                timeZone: 'Asia/Kolkata',

                day: '2-digit',

                month: '2-digit',

                year: 'numeric',

                hour: '2-digit',

                minute: '2-digit',

                hour12: true

            })

        }

    }

}

</script>
