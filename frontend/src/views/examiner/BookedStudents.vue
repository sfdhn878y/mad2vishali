
<template>

    <div class="min-vh-100">

        <Navbar role="Examiner" />

        <div class="d-flex flex-column flex-md-row">

            <Sidebar role="Examiner" />

            <main class="gradex-content">

                <h2 class="gradex-page-title">
                    Booked Students
                </h2>

                <p class="text-muted mb-4">
                    View and manage student examination bookings.
                </p>

                <!-- Success and Error Messages -->

                <div
                    v-if="successMessage"
                    class="alert alert-success"
                >
                    {{ successMessage }}
                </div>

                <div
                    v-if="errorMessage"
                    class="alert alert-danger"
                >
                    {{ errorMessage }}
                </div>

                <!-- Booking Statistics -->

                <div class="row g-3 mb-4">

                    <div
                        v-for="stat in statistics"
                        :key="stat.title"
                        class="col-sm-6 col-lg-3"
                    >

                        <div class="card gradex-card p-4 h-100">

                            <p class="text-muted mb-2">
                                {{ stat.title }}
                            </p>

                            <h3
                                class="mb-0"
                                :class="stat.color"
                            >
                                {{ loading || loadFailed
                                    ? '—'
                                    : stat.value }}
                            </h3>

                        </div>

                    </div>

                </div>

                <!-- Search and Filters -->

                <div class="card gradex-card p-4 mb-4">

                    <div class="row g-3">

                        <div class="col-12">

                            <label class="form-label">
                                Search Student
                            </label>

                            <input
                                type="text"
                                class="form-control"
                                v-model="search"
                                placeholder="Search by name, email or student ID..."
                            >

                        </div>

                        <!-- Examination Filter -->

                        <div class="col-md-6">

                            <label class="form-label">
                                Examination
                            </label>

                            <select
                                class="form-select"
                                v-model="examFilter"
                                @change="slotFilter = 'All'"
                            >

                                <option value="All">
                                    All Examinations
                                </option>

                                <option
                                    v-for="exam in examinationOptions"
                                    :key="exam.id"
                                    :value="exam.id"
                                >
                                    {{ exam.name }}
                                </option>

                            </select>

                        </div>

                        <!-- Slot Filter -->

                        <div class="col-md-6">

                            <label class="form-label">
                                Examination Slot
                            </label>

                            <select
                                class="form-select"
                                v-model="slotFilter"
                            >

                                <option value="All">
                                    All Slots
                                </option>

                                <option
                                    v-for="slot in slotOptions"
                                    :key="slot.id"
                                    :value="slot.id"
                                >
                                    {{ slot.label }}
                                </option>

                            </select>

                        </div>

                        <!-- Booking Status Filter -->

                        <div class="col-md-6">

                            <label class="form-label">
                                Booking Status
                            </label>

                            <select
                                class="form-select"
                                v-model="bookingFilter"
                            >

                                <option value="All">
                                    All Booking Status
                                </option>

                                <option value="Booked">
                                    Booked
                                </option>

                                <option value="Completed">
                                    Completed
                                </option>

                                <option value="Cancelled">
                                    Cancelled
                                </option>

                            </select>

                        </div>

                        <!-- Evaluation Status Filter -->

                        <div class="col-md-6">

                            <label class="form-label">
                                Evaluation Status
                            </label>

                            <select
                                class="form-select"
                                v-model="evaluationFilter"
                            >

                                <option value="All">
                                    All Evaluation Status
                                </option>

                                <option value="Pending">
                                    Pending
                                </option>

                                <option value="Evaluated">
                                    Evaluated
                                </option>

                                <option value="Not Applicable">
                                    Not Applicable
                                </option>

                            </select>

                        </div>

                        <div class="col-12 d-flex gap-2">

                            <button
                                class="btn btn-outline-secondary"
                                @click="resetFilters"
                            >
                                Clear Filters
                            </button>

                            <button
                                class="btn btn-outline-primary"
                                @click="loadBookings"
                                :disabled="loading || updatingId !== null"
                            >
                                Refresh
                            </button>

                        </div>

                    </div>

                </div>

                <!-- Individual Booking Details -->

                <div
                    v-if="selectedBooking"
                    class="card gradex-card p-4 mb-4"
                >

                    <div class="d-flex justify-content-between
                                align-items-center mb-4">

                        <h5 class="mb-0">
                            Student Booking Details
                        </h5>

                        <button
                            class="btn btn-outline-secondary btn-sm"
                            @click="selectedBooking = null"
                        >
                            Close
                        </button>

                    </div>

                    <!-- Student Information -->

                    <h6 class="text-primary mb-3">
                        Student Information
                    </h6>

                    <div class="row g-3">

                        <div class="col-md-6">

                            <small class="text-muted">
                                Student ID
                            </small>

                            <p class="fw-semibold">
                                {{ selectedBooking.student_id }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Student Name
                            </small>

                            <p class="fw-semibold">
                                {{ selectedBooking.student_name }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Email
                            </small>

                            <p>
                                {{ selectedBooking.student_email }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Phone Number
                            </small>

                            <p>
                                {{ selectedBooking.student_phone || '-' }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Account Status
                            </small>

                            <p
                                :class="selectedBooking.student_is_blocked
                                    ? 'text-danger'
                                    : 'text-success'"
                            >

                                {{ selectedBooking.student_is_blocked
                                    ? 'Blocked'
                                    : 'Active' }}

                            </p>

                        </div>

                    </div>

                    <hr>

                    <!-- Examination Information -->

                    <h6 class="text-primary mb-3">
                        Examination Information
                    </h6>

                    <div class="row g-3">

                        <div class="col-md-6">

                            <small class="text-muted">
                                Examination
                            </small>

                            <p>
                                {{ selectedBooking.exam_name }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Course
                            </small>

                            <p>

                                {{ selectedBooking.course_code }} -
                                {{ selectedBooking.course_name }}

                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Examination Type
                            </small>

                            <p>
                                {{ selectedBooking.exam_type }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Maximum Marks
                            </small>

                            <p>
                                {{ selectedBooking.max_marks }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Examination Date
                            </small>

                            <p>

                                {{ formatDate(
                                    selectedBooking.slot_date
                                ) }}

                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Examination Time (IST)
                            </small>

                            <p>

                                {{ formatTime(
                                    selectedBooking.slot_time
                                ) }}

                                -

                                {{ formatTime(
                                    selectedBooking.end_time
                                ) }}

                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Assigned Examiner
                            </small>

                            <p>
                                {{ selectedBooking.examiner_name }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Meeting Link
                            </small>

                            <p>

                                <a
                                    v-if="isValidMeetingLink(
                                        selectedBooking.meeting_link
                                    )"
                                    :href="selectedBooking.meeting_link"
                                    target="_blank"
                                    rel="noopener noreferrer"
                                >
                                    Open Meeting
                                </a>

                                <span v-else>
                                    Not provided
                                </span>

                            </p>

                        </div>

                    </div>

                    <hr>

                    <!-- Booking Information -->

                    <h6 class="text-primary mb-3">
                        Booking and Evaluation Information
                    </h6>

                    <div class="row g-3">

                        <div class="col-md-6">

                            <small class="text-muted">
                                Booking ID
                            </small>

                            <p>
                                {{ selectedBooking.id }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Booked On (IST)
                            </small>

                            <p>

                                {{ formatBookingDate(
                                    selectedBooking.booking_date
                                ) }}

                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Booking Status
                            </small>

                            <p>

                                <span
                                    class="badge"
                                    :class="bookingStatusClass(
                                        selectedBooking.booking_status
                                    )"
                                >
                                    {{ selectedBooking.booking_status }}
                                </span>

                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Evaluation Status
                            </small>

                            <p>

                                <span
                                    class="badge"
                                    :class="evaluationStatusClass(
                                        selectedBooking.evaluation_status
                                    )"
                                >
                                    {{ selectedBooking.evaluation_status }}
                                </span>

                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Marks Obtained
                            </small>

                            <p>

                                {{ selectedBooking.total_marks !== null

                                    ? `${selectedBooking.total_marks} /
                                       ${selectedBooking.max_marks}`

                                    : 'Not evaluated' }}

                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Results Status
                            </small>

                            <p>

                                {{ selectedBooking.results_published
                                    ? 'Published'
                                    : 'Not Published' }}

                            </p>

                        </div>

                    </div>

                    <!-- Completion Permission -->

                    <div
                        v-if="selectedBooking.booking_status === 'Booked'"
                        class="alert"
                        :class="selectedBooking.can_complete
                            ? 'alert-success'
                            : 'alert-warning'"
                    >

                        {{ selectedBooking.completion_message }}

                    </div>

                    <!-- Booking Actions -->

                    <div class="d-flex flex-wrap gap-2">

                        <button
                            v-if="selectedBooking.booking_status === 'Booked'"
                            class="btn btn-success"
                            :disabled="!selectedBooking.can_complete
                                || updatingId !== null
                                || loading"
                            @click="completeBooking(selectedBooking)"
                        >
                            Mark Completed
                        </button>

                        <button
                            v-if="canEvaluate(selectedBooking)"
                            class="btn btn-gradex"
                            @click="goToEvaluation(selectedBooking.id)"
                        >
                            Evaluate Student
                        </button>

                    </div>

                </div>

                <!-- Loading State -->

                <div
                    v-if="loading || loadingDetails"
                    class="alert alert-info"
                >
                    Loading student booking information...
                </div>

                <!-- Loading Failure -->

                <div
                    v-if="loadFailed && !loading"
                    class="card gradex-card p-4 text-center"
                >

                    <p class="text-muted">
                        Unable to retrieve student bookings.
                    </p>

                    <button
                        class="btn btn-gradex"
                        @click="loadBookings"
                    >
                        Retry
                    </button>

                </div>

                <!-- Student Bookings Table -->

                <div
                    v-if="!loading && !loadFailed"
                    class="card gradex-card p-4"
                >

                    <div class="d-flex justify-content-between
                                align-items-center mb-3">

                        <h5 class="mb-0">
                            Student Bookings
                        </h5>

                        <small class="text-muted">

                            Showing {{ filteredBookings.length }}
                            of {{ bookings.length }} bookings

                        </small>

                    </div>

                    <div class="table-responsive">

                        <table class="table gradex-table
                                      table-hover align-middle">

                            <thead>

                                <tr>

                                    <th>S.No.</th>

                                    <th>Student</th>

                                    <th>Examination</th>

                                    <th>Slot</th>

                                    <th>Booking Status</th>

                                    <th>Evaluation</th>

                                    <th>Actions</th>

                                </tr>

                            </thead>

                            <tbody>

                                <tr
                                    v-for="(booking, index)
                                        in filteredBookings"
                                    :key="booking.id"
                                >

                                    <td>{{ index + 1 }}</td>

                                    <td>

                                        <div class="fw-semibold">
                                            {{ booking.student_name }}
                                        </div>

                                        <small class="text-muted">
                                            {{ booking.student_email }}
                                        </small>

                                    </td>

                                    <td>

                                        <div>
                                            {{ booking.exam_name }}
                                        </div>

                                        <small class="text-muted">
                                            {{ booking.course_code }}
                                        </small>

                                    </td>

                                    <td>

                                        <div>
                                            {{ formatDate(
                                                booking.slot_date
                                            ) }}
                                        </div>

                                        <small class="text-muted">

                                            {{ formatTime(
                                                booking.slot_time
                                            ) }}

                                            -

                                            {{ formatTime(
                                                booking.end_time
                                            ) }}

                                        </small>

                                    </td>

                                    <td>

                                        <span
                                            class="badge"
                                            :class="bookingStatusClass(
                                                booking.booking_status
                                            )"
                                        >
                                            {{ booking.booking_status }}
                                        </span>

                                    </td>

                                    <td>

                                        <span
                                            class="badge"
                                            :class="evaluationStatusClass(
                                                booking.evaluation_status
                                            )"
                                        >
                                            {{ booking.evaluation_status }}
                                        </span>

                                    </td>

                                    <td>

                                        <div class="d-flex flex-wrap gap-2">

                                            <button
                                                class="btn
                                                    btn-outline-primary
                                                    btn-sm"
                                                @click="viewBooking(
                                                    booking.id
                                                )"
                                                :disabled="loadingDetails
                                                    || updatingId !== null"
                                            >
                                                View
                                            </button>

                                            <button
                                                v-if="booking.booking_status
                                                    === 'Booked'"
                                                class="btn
                                                    btn-outline-success
                                                    btn-sm"
                                                :disabled="!booking.can_complete
                                                    || updatingId !== null
                                                    || loadingDetails"
                                                :title="
                                                    booking.completion_message
                                                "
                                                @click="completeBooking(
                                                    booking
                                                )"
                                            >

                                                {{ updatingId === booking.id
                                                    ? 'Updating...'
                                                    : 'Complete' }}

                                            </button>

                                            <button
                                                v-if="canEvaluate(booking)"
                                                class="btn btn-gradex btn-sm"
                                                @click="goToEvaluation(
                                                    booking.id
                                                )"
                                            >
                                                Evaluate
                                            </button>

                                        </div>

                                    </td>

                                </tr>

                                <!-- Empty Table -->

                                <tr v-if="filteredBookings.length === 0">

                                    <td
                                        colspan="7"
                                        class="text-center text-muted py-5"
                                    >

                                        <h6>

                                            {{ bookings.length === 0
                                                ? 'No student bookings yet'
                                                : 'No matching bookings' }}

                                        </h6>

                                        <p class="mb-0">

                                            {{ bookings.length === 0
                                                ? 'Student bookings will appear here once slots are reserved.'
                                                : 'Try changing your search or filters.' }}

                                        </p>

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
import api from '../../services/api.js'

export default {

    name: 'BookedStudents',

    components: {
        Navbar,
        Sidebar
    },

    data() {

        return {

            bookings: [],

            selectedBooking: null,

            search: '',

            examFilter: 'All',

            slotFilter: 'All',

            bookingFilter: 'All',

            evaluationFilter: 'All',

            loading: false,

            loadingDetails: false,

            loadFailed: false,

            updatingId: null,

            successMessage: '',

            errorMessage: ''

        }

    },

    computed: {

        // Booking Statistics

        statistics() {

            return [

                {
                    title: 'Total Bookings',
                    value: this.bookings.length,
                    color: 'text-primary'
                },

                {
                    title: 'Booked',
                    value: this.bookings.filter(
                        booking => booking.booking_status === 'Booked'
                    ).length,
                    color: 'text-info'
                },

                {
                    title: 'Completed',
                    value: this.bookings.filter(
                        booking => booking.booking_status === 'Completed'
                    ).length,
                    color: 'text-success'
                },

                {
                    title: 'Cancelled',
                    value: this.bookings.filter(
                        booking => booking.booking_status === 'Cancelled'
                    ).length,
                    color: 'text-danger'
                }

            ]

        },


        // Unique Examination Options

        examinationOptions() {

            const examinations = new Map()

            this.bookings.forEach(booking => {

                if (booking.exam_id !== null) {

                    examinations.set(

                        booking.exam_id,

                        {
                            id: booking.exam_id,
                            name: booking.exam_name
                        }

                    )

                }

            })

            return Array.from(examinations.values())

        },


        // Unique Slot Options

        slotOptions() {

            const slots = new Map()

            this.bookings.forEach(booking => {

                if (

                    this.examFilter === 'All' ||

                    booking.exam_id === this.examFilter

                ) {

                    slots.set(

                        booking.slot_id,

                        {

                            id: booking.slot_id,

                            label:
                                `${booking.exam_name} - ` +
                                `${this.formatDate(booking.slot_date)} ` +
                                `${this.formatTime(booking.slot_time)} - ` +
                                `${this.formatTime(booking.end_time)}`

                        }

                    )

                }

            })

            return Array.from(slots.values())

        },


        // Search and Filter Bookings

        filteredBookings() {

            const keyword = this.search.trim().toLowerCase()

            return this.bookings.filter(booking => {

                const matchesSearch =

                    (booking.student_name || '')
                        .toLowerCase().includes(keyword) ||

                    (booking.student_email || '')
                        .toLowerCase().includes(keyword) ||

                    String(booking.student_id)
                        .includes(keyword)

                const matchesExam =

                    this.examFilter === 'All' ||

                    booking.exam_id === this.examFilter

                const matchesSlot =

                    this.slotFilter === 'All' ||

                    booking.slot_id === this.slotFilter

                const matchesBookingStatus =

                    this.bookingFilter === 'All' ||

                    booking.booking_status === this.bookingFilter

                const matchesEvaluationStatus =

                    this.evaluationFilter === 'All' ||

                    booking.evaluation_status === this.evaluationFilter

                return (

                    matchesSearch &&

                    matchesExam &&

                    matchesSlot &&

                    matchesBookingStatus &&

                    matchesEvaluationStatus

                )

            })

        }

    },

    mounted() {

        this.loadBookings()

    },

    methods: {

        // Handle API Errors

        handleError(error, defaultMessage) {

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

                defaultMessage

        },


        // Retrieve Student Bookings

        async loadBookings() {

            if (this.loading) {

                return

            }

            this.loading = true

            this.loadFailed = false

            this.errorMessage = ''

            try {

                const response = await api.get(

                    '/examiner/bookings'

                )

                this.bookings = response.data

                // Reset invalid filters after refreshing

                if (

                    this.examFilter !== 'All' &&

                    !this.examinationOptions.some(

                        exam => exam.id === this.examFilter

                    )

                ) {

                    this.examFilter = 'All'

                    this.slotFilter = 'All'

                }

                if (

                    this.slotFilter !== 'All' &&

                    !this.slotOptions.some(

                        slot => slot.id === this.slotFilter

                    )

                ) {

                    this.slotFilter = 'All'

                }

                // Refresh selected booking details

                if (this.selectedBooking) {

                    this.selectedBooking =

                        this.bookings.find(

                            booking => booking.id ===
                                this.selectedBooking.id

                        ) || null

                }

            }

            catch (error) {

                this.loadFailed = true

                this.bookings = []

                this.selectedBooking = null

                this.handleError(

                    error,

                    'Unable to load student bookings.'

                )

            }

            finally {

                this.loading = false

            }

        },


        // Retrieve Individual Booking Details

        async viewBooking(bookingId) {

            if (
                this.loadingDetails ||
                this.updatingId !== null
            ) {

                return

            }

            this.loadingDetails = true

            this.errorMessage = ''

            this.successMessage = ''

            this.selectedBooking = null

            try {

                const response = await api.get(

                    `/examiner/bookings/${bookingId}`

                )

                this.selectedBooking = response.data

                window.scrollTo({

                    top: 0,

                    behavior: 'smooth'

                })

            }

            catch (error) {

                this.handleError(

                    error,

                    'Unable to retrieve booking details.'

                )

            }

            finally {

                this.loadingDetails = false

            }

        },


        // Mark Examination as Completed

        async completeBooking(booking) {

            if (
                this.updatingId !== null ||
                this.loadingDetails ||
                this.loading
            ) {

                return

            }

            if (!booking.can_complete) {

                this.errorMessage = booking.completion_message

                return

            }

            const confirmed = window.confirm(

                `Mark ${booking.student_name}'s examination as completed?`

            )

            if (!confirmed) {

                return

            }

            this.updatingId = booking.id

            this.successMessage = ''

            this.errorMessage = ''

            try {

                const response = await api.patch(

                    `/examiner/bookings/${booking.id}/complete`

                )

                this.successMessage = response.data.message

                if (

                    this.selectedBooking &&

                    this.selectedBooking.id === booking.id

                ) {

                    this.selectedBooking = response.data.booking

                }

                await this.loadBookings()

            }

            catch (error) {

                this.handleError(

                    error,

                    'Unable to complete examination booking.'

                )

            }

            finally {

                this.updatingId = null

            }

        },


        // Check Evaluation Eligibility

        canEvaluate(booking) {

            return (

                booking.booking_status === 'Completed' &&

                booking.evaluation_status === 'Pending' &&

                !booking.results_published

            )

        },


        // Navigate to Evaluation Page

        goToEvaluation(bookingId) {

            const route = this.$router.resolve({

                path: '/examiner/evaluations',

                query: {

                    booking_id: bookingId

                }

            })

            if (route.matched.length === 0) {

                window.alert(

                    'Evaluation Management will be available in the next milestone.'

                )

                return

            }

            this.$router.push({

                path: '/examiner/evaluations',

                query: {

                    booking_id: bookingId

                }

            })

        },


        // Reset Search and Filters

        resetFilters() {

            this.search = ''

            this.examFilter = 'All'

            this.slotFilter = 'All'

            this.bookingFilter = 'All'

            this.evaluationFilter = 'All'

        },


        // Booking Status Colour

        bookingStatusClass(status) {

            if (status === 'Booked') {

                return 'bg-primary'

            }

            if (status === 'Completed') {

                return 'bg-success'

            }

            if (status === 'Cancelled') {

                return 'bg-danger'

            }

            return 'bg-secondary'

        },


        // Evaluation Status Colour

        evaluationStatusClass(status) {

            if (status === 'Evaluated') {

                return 'bg-success'

            }

            if (status === 'Pending') {

                return 'bg-warning text-dark'

            }

            return 'bg-secondary'

        },


        // Validate Meeting Link

        isValidMeetingLink(value) {

            if (!value) {

                return false

            }

            try {

                const url = new URL(value)

                return (

                    url.protocol === 'http:' ||

                    url.protocol === 'https:'

                ) && Boolean(url.hostname)

            }

            catch {

                return false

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


        // Convert UTC Booking Timestamp to IST

        formatBookingDate(value) {

            if (!value) {

                return '-'

            }

            const utcValue =

                /(?:Z|[+-]\d{2}:\d{2})$/i.test(value)

                    ? value

                    : `${value}Z`

            const bookingDate = new Date(utcValue)

            if (Number.isNaN(bookingDate.getTime())) {

                return '-'

            }

            return bookingDate.toLocaleString('en-IN', {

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
