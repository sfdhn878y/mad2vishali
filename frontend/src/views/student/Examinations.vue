
<template>

    <div class="min-vh-100">

        <Navbar role="Student" />

        <div class="d-flex flex-column flex-md-row">

            <Sidebar role="Student" />

            <main class="gradex-content">

                <!-- Page Heading -->

                <div class="d-flex flex-wrap
                            justify-content-between
                            align-items-center gap-3 mb-4">

                    <div>

                        <h2 class="gradex-page-title">
                            Available Examinations
                        </h2>

                        <p class="text-muted mb-0">
                            Browse examinations and find suitable
                            examination slots.
                        </p>

                    </div>

                    <button
                        class="btn btn-gradex"
                        :disabled="loading"
                        @click="refreshPage"
                    >
                        Refresh Examinations
                    </button>

                </div>

                <!-- Messages -->

                <div
                    v-if="errorMessage"
                    class="alert alert-danger"
                >
                    {{ errorMessage }}
                </div>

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

                <!-- Statistics Cards -->

                <div class="row g-3 mb-4">

                    <div
                        v-for="stat in statisticsCards"
                        :key="stat.title"
                        class="col-sm-6 col-xl-3"
                    >

                        <div class="card gradex-card p-4 h-100">

                            <p class="text-muted mb-2">
                                {{ stat.title }}
                            </p>

                            <h2
                                class="mb-0"
                                :class="stat.color"
                            >
                                {{ loading || loadFailed ? '-' : stat.value }}
                            </h2>

                        </div>

                    </div>

                </div>

                <!-- Search and Filters -->

                <div class="card gradex-card p-4 mb-4">

                    <h5 class="mb-3">
                        Search and Filter
                    </h5>

                    <form @submit.prevent="loadExaminations">

                        <div class="row g-3">

                            <!-- Search -->

                            <div class="col-12">

                                <label class="form-label">
                                    Search Examinations
                                </label>

                                <input
                                    type="text"
                                    class="form-control"
                                    v-model.trim="search"
                                    placeholder="Search by examination or course..."
                                />

                            </div>

                            <!-- Course Filter -->

                            <div class="col-md-4">

                                <label class="form-label">
                                    Course
                                </label>

                                <select
                                    class="form-select"
                                    v-model="courseFilter"
                                >

                                    <option value="">
                                        All Courses
                                    </option>

                                    <option
                                        v-for="course in filterOptions.courses"
                                        :key="course.id"
                                        :value="course.id"
                                    >

                                        {{ course.course_code }}

                                        -

                                        {{ course.course_name }}

                                    </option>

                                </select>

                            </div>

                            <!-- Examination Type Filter -->

                            <div class="col-md-4">

                                <label class="form-label">
                                    Examination Type
                                </label>

                                <select
                                    class="form-select"
                                    v-model="typeFilter"
                                >

                                    <option value="">
                                        All Examination Types
                                    </option>

                                    <option
                                        v-for="type in filterOptions.exam_types"
                                        :key="type"
                                        :value="type"
                                    >
                                        {{ type }}
                                    </option>

                                </select>

                            </div>

                            <!-- Booking Status Filter -->

                            <div class="col-md-4">

                                <label class="form-label">
                                    Booking Status
                                </label>

                                <select
                                    class="form-select"
                                    v-model="statusFilter"
                                >

                                    <option value="">
                                        All Booking Statuses
                                    </option>

                                    <option
                                        v-for="status
                                            in filterOptions.booking_statuses"
                                        :key="status"
                                        :value="status"
                                    >
                                        {{ status }}
                                    </option>

                                </select>

                            </div>

                            <!-- Filter Buttons -->

                            <div class="col-12">

                                <div class="d-flex flex-wrap gap-2">

                                    <button
                                        type="submit"
                                        class="btn btn-gradex"
                                        :disabled="loading"
                                    >
                                        Apply Filters
                                    </button>

                                    <button
                                        type="button"
                                        class="btn btn-outline-secondary"
                                        :disabled="loading"
                                        @click="resetFilters"
                                    >
                                        Reset Filters
                                    </button>

                                </div>

                            </div>

                        </div>

                    </form>

                </div>

                <!-- Loading State -->

                <div
                    v-if="loading"
                    class="alert alert-info"
                >
                    Loading examinations...
                </div>

                <!-- Failed Request -->

                <div
                    v-else-if="loadFailed"
                    class="card gradex-card p-5 text-center"
                >

                    <h5>Unable to load examinations</h5>

                    <p class="text-muted">
                        Please try again.
                    </p>

                    <button
                        class="btn btn-gradex align-self-center"
                        @click="refreshPage"
                    >
                        Retry
                    </button>

                </div>

                <!-- Examination Records -->

                <div v-else>

                    <div class="d-flex flex-wrap
                                justify-content-between
                                align-items-center mb-3">

                        <h5 class="mb-0">
                            Examination Records
                        </h5>

                        <small class="text-muted">

                            Showing {{ examinations.length }}

                            examination(s)

                        </small>

                    </div>

                    <!-- Empty State -->

                    <div
                        v-if="examinations.length === 0"
                        class="card gradex-card p-5 text-center"
                    >

                        <h5>
                            No Examinations Found
                        </h5>

                        <p class="text-muted mb-3">

                            No examinations match your current filters,
                            or there are no active examinations.

                        </p>

                        <button
                            class="btn btn-outline-primary
                                   align-self-center"
                            @click="resetFilters"
                        >
                            Clear Filters
                        </button>

                    </div>

                    <!-- Examination Cards -->

                    <div
                        v-else
                        class="row g-3"
                    >

                        <div
                            v-for="exam in examinations"
                            :key="exam.id"
                            class="col-lg-6"
                        >

                            <div class="card gradex-card p-4 h-100">

                                <!-- Examination Heading -->

                                <div class="d-flex flex-wrap
                                            justify-content-between
                                            align-items-start gap-2 mb-2">

                                    <h5 class="mb-0">
                                        {{ exam.exam_name }}
                                    </h5>

                                    <span
                                        class="badge"
                                        :class="statusClass(
                                            exam.booking_status
                                        )"
                                    >
                                        {{ exam.booking_status }}
                                    </span>

                                </div>

                                <p class="text-muted small">

                                    {{ exam.course_code }}

                                    -

                                    {{ exam.course_name }}

                                </p>

                                <p class="small">

                                    {{ exam.exam_description ||
                                       'No description provided.' }}

                                </p>

                                <hr />

                                <!-- Examination Information -->

                                <div class="row g-3 mb-3">

                                    <div class="col-6">

                                        <small class="text-muted">
                                            Examination Type
                                        </small>

                                        <div class="fw-semibold">
                                            {{ exam.exam_type }}
                                        </div>

                                    </div>

                                    <div class="col-6">

                                        <small class="text-muted">
                                            Examiner
                                        </small>

                                        <div class="fw-semibold">
                                            {{ exam.examiner_name }}
                                        </div>

                                    </div>

                                    <div class="col-6">

                                        <small class="text-muted">
                                            Duration
                                        </small>

                                        <div class="fw-semibold">
                                            {{ exam.duration }} minutes
                                        </div>

                                    </div>

                                    <div class="col-6">

                                        <small class="text-muted">
                                            Maximum Marks
                                        </small>

                                        <div class="fw-semibold">
                                            {{ exam.max_marks }}
                                        </div>

                                    </div>

                                    <div class="col-12">

                                        <small class="text-muted">
                                            Examination Period
                                        </small>

                                        <div>

                                            {{ formatDate(
                                                exam.exam_start_date
                                            ) }}

                                            to

                                            {{ formatDate(
                                                exam.exam_end_date
                                            ) }}

                                        </div>

                                    </div>

                                    <div class="col-12">

                                        <small class="text-muted">
                                            Booking Opens (IST)
                                        </small>

                                        <div>
                                            {{ formatDateTime(
                                                exam.booking_start_time
                                            ) }}
                                        </div>

                                    </div>

                                    <div class="col-12">

                                        <small class="text-muted">
                                            Booking Deadline (IST)
                                        </small>

                                        <div>
                                            {{ formatDateTime(
                                                exam.booking_end_time
                                            ) }}
                                        </div>

                                    </div>

                                </div>

                                <!-- Slot Availability -->

                                <div class="bg-light rounded p-3 mb-3">

                                    <div class="row text-center">

                                        <div class="col-4">

                                            <small class="text-muted">
                                                Total Slots
                                            </small>

                                            <h5 class="mt-2 mb-0">
                                                {{ exam.total_slots }}
                                            </h5>

                                        </div>

                                        <div class="col-4">

                                            <small class="text-muted">
                                                Available Slots
                                            </small>

                                            <h5 class="text-primary mt-2 mb-0">
                                                {{ exam.available_slots }}
                                            </h5>

                                        </div>

                                        <div class="col-4">

                                            <small class="text-muted">
                                                Available Seats
                                            </small>

                                            <h5
                                                class="mt-2 mb-0"
                                                :class="
                                                    exam.available_seats > 0
                                                    ? 'text-success'
                                                    : 'text-danger'
                                                "
                                            >
                                                {{ exam.available_seats }}
                                            </h5>

                                        </div>

                                    </div>

                                    <small class="text-muted d-block mt-2">
                                        Seat availability does not guarantee
                                        booking eligibility.
                                    </small>

                                </div>

                                <!-- Booking Eligibility -->

                                <div
                                    class="alert small mb-3"
                                    :class="eligibilityClass(exam)"
                                >
                                    {{ exam.booking_message }}
                                </div>

                                <!-- Examination Actions -->

                                <div class="d-flex flex-wrap gap-2 mt-auto">

                                    <button
                                        v-if="exam.can_book"
                                        class="btn btn-gradex"
                                        @click="viewExamination(exam.id)"
                                    >
                                        View Available Slots
                                    </button>

                                    <button
                                        v-else-if="exam.already_booked"
                                        class="btn btn-outline-primary"
                                        @click="viewBooking(
                                            exam.existing_booking_id
                                        )"
                                    >
                                        View Booking
                                    </button>

                                    <button
                                        v-else
                                        class="btn btn-secondary"
                                        disabled
                                    >
                                        Booking Unavailable
                                    </button>

                                    <button
                                        class="btn btn-outline-secondary"
                                        @click="viewExamination(exam.id)"
                                    >
                                        View Details
                                    </button>

                                </div>

                            </div>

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

    name: 'StudentExaminations',

    components: {
        Navbar,
        Sidebar
    },

    data() {

        return {

            examinations: [],

            filterOptions: {

                courses: [],

                exam_types: [],

                booking_statuses: []

            },

            search: '',

            courseFilter: '',

            typeFilter: '',

            statusFilter: '',

            loading: false,

            loadFailed: false,

            errorMessage: '',

            infoMessage: ''

        }

    },

    computed: {

        // Statistics for currently displayed records

        statisticsCards() {

            return [

                {

                    title: 'Matching Examinations',

                    value: this.examinations.length,

                    color: 'text-dark'

                },

                {

                    title: 'Open for Booking',

                    value: this.examinations.filter(

                        exam => exam.can_book

                    ).length,

                    color: 'text-success'

                },

                {

                    title: 'Already Booked',

                    value: this.examinations.filter(

                        exam => exam.booking_status === 'Already Booked'

                    ).length,

                    color: 'text-primary'

                },

                {

                    title: 'Not Yet Open',

                    value: this.examinations.filter(

                        exam => exam.booking_status === 'Not Yet Open'

                    ).length,

                    color: 'text-warning'

                }

            ]

        }

    },

    mounted() {

        this.refreshPage()

    },

    methods: {

        // Retrieve Dynamic Filter Options

        async loadFilterOptions() {

            const response = await api.get(

                '/student/examinations/filters'

            )

            this.filterOptions = response.data

        },


        // Prepare Search and Filter Parameters

        getFilterParameters() {

            const params = {}

            if (this.search) {

                params.search = this.search

            }

            if (this.courseFilter) {

                params.course_id = this.courseFilter

            }

            if (this.typeFilter) {

                params.exam_type = this.typeFilter

            }

            if (this.statusFilter) {

                params.booking_status = this.statusFilter

            }

            return params

        },


        // Retrieve Examination Records

        async loadExaminations() {

            if (this.loading) {

                return

            }

            this.loading = true

            this.loadFailed = false

            this.errorMessage = ''

            this.infoMessage = ''

            try {

                const response = await api.get(

                    '/student/examinations',

                    {

                        params: this.getFilterParameters()

                    }

                )

                this.examinations = response.data

            }

            catch (error) {

                this.examinations = []

                this.loadFailed = true

                this.handleError(error)

            }

            finally {

                this.loading = false

            }

        },


        // Refresh Filter Options and Examinations

        async refreshPage() {

            if (this.loading) {

                return

            }

            this.loading = true

            this.loadFailed = false

            this.errorMessage = ''

            this.infoMessage = ''

            try {

                await this.loadFilterOptions()

                // Remove filters that are no longer valid

                if (

                    this.courseFilter &&

                    !this.filterOptions.courses.some(

                        course => course.id === this.courseFilter

                    )

                ) {

                    this.courseFilter = ''

                }

                if (

                    this.typeFilter &&

                    !this.filterOptions.exam_types.includes(

                        this.typeFilter

                    )

                ) {

                    this.typeFilter = ''

                }

                if (

                    this.statusFilter &&

                    !this.filterOptions.booking_statuses.includes(

                        this.statusFilter

                    )

                ) {

                    this.statusFilter = ''

                }

                const response = await api.get(

                    '/student/examinations',

                    {

                        params: this.getFilterParameters()

                    }

                )

                this.examinations = response.data

            }

            catch (error) {

                this.examinations = []

                this.loadFailed = true

                this.handleError(error)

            }

            finally {

                this.loading = false

            }

        },


        // Reset Search and Filters

        async resetFilters() {

            if (this.loading) {

                return

            }

            this.search = ''

            this.courseFilter = ''

            this.typeFilter = ''

            this.statusFilter = ''

            await this.refreshPage()

        },


        // Booking Status Badge

        statusClass(status) {

            const classes = {

                'Booking Open': 'bg-success',

                'Not Yet Open': 'bg-warning text-dark',

                'Booking Closed': 'bg-secondary',

                'Already Booked': 'bg-primary',

                'Completed': 'bg-success',

                'No Available Slots': 'bg-danger',

                'Unavailable': 'bg-secondary'

            }

            return classes[status] || 'bg-secondary'

        },


        // Booking Eligibility Message Styling

        eligibilityClass(exam) {

            if (exam.can_book) {

                return 'alert-success'

            }

            if (exam.already_booked) {

                return 'alert-info'

            }

            if (exam.booking_status === 'No Available Slots') {

                return 'alert-danger'

            }

            return 'alert-warning'

        },


        // Navigate to Examination Details

        viewExamination(examId) {

            const path = `/student/examinations/${examId}`

            const route = this.$router.resolve(path)

            if (route.matched.length === 0) {

                this.infoMessage =

                    'Examination details and available slots ' +

                    'will be available in the next milestone.'

                window.scrollTo({

                    top: 0,

                    behavior: 'smooth'

                })

                return

            }

            this.$router.push(path)

        },


        // Navigate to Existing Booking

        viewBooking(bookingId) {

            const destination = {

                path: '/student/bookings',

                query: {

                    booking_id: bookingId

                }

            }

            const route = this.$router.resolve(destination)

            if (route.matched.length === 0) {

                this.infoMessage =

                    'Booking management will be available ' +

                    'in an upcoming milestone.'

                window.scrollTo({

                    top: 0,

                    behavior: 'smooth'

                })

                return

            }

            this.$router.push(destination)

        },


        // Format Examination Date

        formatDate(value) {

            if (!value) {

                return '-'

            }

            const [year, month, day] = value.split('-')

            return `${day}/${month}/${year}`

        },


        // Format Booking Date and Time

        formatDateTime(value) {

            if (!value) {

                return '-'

            }

            const [datePart, timePart] = value.split('T')

            return (

                this.formatDate(datePart) +

                ' ' +

                (timePart ? timePart.substring(0, 5) : '')

            )

        },


        // Handle API Errors

        handleError(error) {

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

                'Unable to retrieve examinations. Please try again.'

        }

    }

}

</script>
