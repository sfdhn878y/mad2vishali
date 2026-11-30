
<template>

    <div class="min-vh-100">

        <Navbar role="Student" />

        <div class="d-flex flex-column flex-md-row">

            <Sidebar role="Student" />

            <main class="gradex-content">

                <!-- Page Heading -->

                <div class="d-flex flex-wrap justify-content-between
                            align-items-center gap-3 mb-4">

                    <div>

                        <h2 class="gradex-page-title">
                            My Bookings
                        </h2>

                        <p class="text-muted mb-0">
                            View and manage your examination bookings.
                        </p>

                    </div>

                    <div class="d-flex flex-wrap gap-2">

                        <button
                            class="btn btn-outline-primary"
                            :disabled="loading || cancelling"
                            @click="loadBookings"
                        >
                            Refresh Bookings
                        </button>

                        <button
                            class="btn btn-gradex"
                            @click="browseExaminations"
                        >
                            Browse Examinations
                        </button>

                    </div>

                </div>

                <!-- Messages -->

                <div
                    v-if="errorMessage"
                    class="alert alert-danger"
                >
                    {{ errorMessage }}
                </div>

                <div
                    v-if="successMessage"
                    class="alert alert-success alert-dismissible"
                >

                    {{ successMessage }}

                    <button
                        type="button"
                        class="btn-close"
                        @click="successMessage = ''"
                    ></button>

                </div>

                <!-- Statistics Cards -->

                <div class="row g-3 mb-4">

                    <div
                        v-for="stat in statisticsCards"
                        :key="stat.title"
                        class="col-6 col-xl-3"
                    >

                        <div class="card gradex-card p-3 h-100">

                            <p class="text-muted mb-2">
                                {{ stat.title }}
                            </p>

                            <h3
                                class="mb-0"
                                :class="stat.color"
                            >
                                {{ loading || loadFailed ? '-' : stat.value }}
                            </h3>

                        </div>

                    </div>

                </div>

                <!-- Search and Filters -->

                <div class="card gradex-card p-4 mb-4">

                    <h5 class="mb-3">
                        Search and Filter Bookings
                    </h5>

                    <form @submit.prevent="loadBookings">

                        <div class="row g-3">

                            <div class="col-12">

                                <label class="form-label">
                                    Search Bookings
                                </label>

                                <input
                                    type="text"
                                    class="form-control"
                                    v-model.trim="search"
                                    placeholder="Search examination or course..."
                                />

                            </div>

                            <div class="col-md-6">

                                <label class="form-label">
                                    Booking Status
                                </label>

                                <select
                                    class="form-select"
                                    v-model="bookingStatusFilter"
                                >

                                    <option value="">
                                        All Booking Statuses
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

                            <div class="col-md-6">

                                <label class="form-label">
                                    Schedule Status
                                </label>

                                <select
                                    class="form-select"
                                    v-model="scheduleStatusFilter"
                                >

                                    <option value="">
                                        All Schedule Statuses
                                    </option>

                                    <option
                                        v-for="status in scheduleStatuses"
                                        :key="status"
                                        :value="status"
                                    >
                                        {{ status }}
                                    </option>

                                </select>

                            </div>

                            <div class="col-12">

                                <div class="d-flex flex-wrap gap-2">

                                    <button
                                        type="submit"
                                        class="btn btn-gradex"
                                        :disabled="loading || cancelling"
                                    >
                                        Apply Filters
                                    </button>

                                    <button
                                        type="button"
                                        class="btn btn-outline-secondary"
                                        :disabled="loading || cancelling"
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
                    Loading your examination bookings...
                </div>

                <!-- Failed Request -->

                <div
                    v-else-if="loadFailed"
                    class="card gradex-card p-5 text-center"
                >

                    <h5>Unable to Load Bookings</h5>

                    <p class="text-muted">
                        Please try again.
                    </p>

                    <button
                        class="btn btn-gradex align-self-center"
                        @click="loadBookings"
                    >
                        Retry
                    </button>

                </div>

                <!-- Booking Records -->

                <div v-else>

                    <div class="d-flex flex-wrap
                                justify-content-between
                                align-items-center mb-3">

                        <h5 class="mb-0">
                            Booking Records
                        </h5>

                        <small class="text-muted">

                            Showing {{ bookings.length }} booking(s)

                        </small>

                    </div>

                    <!-- Empty State -->

                    <div
                        v-if="bookings.length === 0"
                        class="card gradex-card p-5 text-center"
                    >

                        <h5>No Bookings Found</h5>

                        <p class="text-muted">

                            You have not booked any examinations,
                            or no bookings match your filters.

                        </p>

                        <div class="d-flex flex-wrap
                                    justify-content-center gap-2">

                            <button
                                class="btn btn-gradex"
                                @click="browseExaminations"
                            >
                                Browse Examinations
                            </button>

                            <button
                                class="btn btn-outline-secondary"
                                @click="resetFilters"
                            >
                                Clear Filters
                            </button>

                        </div>

                    </div>

                    <!-- Booking Cards -->

                    <div
                        v-else
                        class="row g-3"
                    >

                        <div
                            v-for="booking in bookings"
                            :key="booking.id"
                            class="col-lg-6"
                        >

                            <div class="card gradex-card p-4 h-100">

                                <div class="d-flex flex-wrap
                                            justify-content-between
                                            align-items-start gap-2">

                                    <div>

                                        <small class="text-muted">

                                            Booking #{{ booking.id }}

                                        </small>

                                        <h5 class="mt-1 mb-1">
                                            {{ booking.exam_name }}
                                        </h5>

                                    </div>

                                    <span
                                        class="badge"
                                        :class="statusClass(
                                            booking.schedule_status
                                        )"
                                    >
                                        {{ booking.schedule_status }}
                                    </span>

                                </div>

                                <p class="text-muted small">

                                    {{ booking.course_code }}

                                    -

                                    {{ booking.course_name }}

                                </p>

                                <hr />

                                <div class="row g-3 mb-3">

                                    <div class="col-6">

                                        <small class="text-muted">
                                            Examination Date
                                        </small>

                                        <div class="fw-semibold">
                                            {{ formatDate(booking.slot_date) }}
                                        </div>

                                    </div>

                                    <div class="col-6">

                                        <small class="text-muted">
                                            Examination Time (IST)
                                        </small>

                                        <div class="fw-semibold">

                                            {{ formatTime(booking.slot_time) }}

                                            -

                                            {{ formatTime(booking.end_time) }}

                                        </div>

                                    </div>

                                    <div class="col-6">

                                        <small class="text-muted">
                                            Examiner
                                        </small>

                                        <div>
                                            {{ booking.examiner_name }}
                                        </div>

                                    </div>

                                    <div class="col-6">

                                        <small class="text-muted">
                                            Duration
                                        </small>

                                        <div>
                                            {{ booking.duration }} minutes
                                        </div>

                                    </div>

                                    <div class="col-6">

                                        <small class="text-muted">
                                            Examination Type
                                        </small>

                                        <div>
                                            {{ booking.exam_type }}
                                        </div>

                                    </div>

                                    <div class="col-6">

                                        <small class="text-muted">
                                            Booking Status
                                        </small>

                                        <div>
                                            {{ booking.booking_status }}
                                        </div>

                                    </div>

                                    <div class="col-12">

                                        <small class="text-muted">
                                            Booked On (IST)
                                        </small>

                                        <div>
                                            {{ formatUtcDateTime(
                                                booking.booking_date
                                            ) }}
                                        </div>

                                    </div>

                                </div>

                                <!-- Evaluation Status -->

                                <div
                                    v-if="booking.booking_status === 'Completed'"
                                    class="alert alert-info small"
                                >

                                    Evaluation Status:

                                    {{ booking.evaluation_status }}

                                </div>

                                <!-- Cancellation Information -->

                                <div
                                    v-if="booking.booking_status === 'Booked'"
                                    class="alert small"
                                    :class="
                                        booking.can_cancel
                                        ? 'alert-info'
                                        : 'alert-warning'
                                    "
                                >

                                    {{ booking.cancellation_message }}

                                    <div class="mt-1">

                                        Cancellation Deadline:

                                        {{ formatLocalDateTime(
                                            booking.booking_deadline
                                        ) }}

                                        IST

                                    </div>

                                </div>

                                <!-- Booking Actions -->

                                <div class="d-flex flex-wrap gap-2 mt-auto">

                                    <button
                                        class="btn btn-gradex"
                                        :disabled="cancelling"
                                        @click="viewBookingDetails(booking.id)"
                                    >
                                        View Details
                                    </button>

                                    <a
                                        v-if="
                                            booking.booking_status === 'Booked'
                                            && isSafeLink(booking.meeting_link)
                                        "
                                        :href="booking.meeting_link"
                                        target="_blank"
                                        rel="noopener noreferrer"
                                        class="btn btn-outline-primary"
                                    >
                                        Meeting Link
                                    </a>

                                    <button
                                        v-if="booking.can_cancel"
                                        class="btn btn-outline-danger"
                                        :disabled="cancelling"
                                        @click="openCancellation(booking)"
                                    >
                                        Cancel Booking
                                    </button>

                                    <button
                                        v-if="
                                            booking.booking_status === 'Completed'
                                            && booking.results_published
                                        "
                                        class="btn btn-outline-success"
                                        @click="viewResults(booking.id)"
                                    >
                                        View Results
                                    </button>

                                    <button
                                        v-if="
                                            booking.booking_status === 'Cancelled'
                                        "
                                        class="btn btn-outline-primary"
                                        @click="browseExaminations"
                                    >
                                        Browse Examinations
                                    </button>

                                </div>

                            </div>

                        </div>

                    </div>

                </div>

                <!-- Booking Details Modal -->

                <div
                    v-if="showDetailsModal"
                    class="modal d-block"
                    tabindex="-1"
                    role="dialog"
                    aria-modal="true"
                    aria-label="Booking details"
                    style="background: rgba(0, 0, 0, 0.5);"
                    @click.self="closeDetails"
                    @keydown.esc="closeDetails"
                >

                    <div class="modal-dialog modal-lg modal-dialog-scrollable">

                        <div class="modal-content">

                            <div class="modal-header">

                                <h5 class="modal-title">
                                    Booking Details
                                </h5>

                                <button
                                    type="button"
                                    class="btn-close"
                                    @click="closeDetails"
                                ></button>

                            </div>

                            <div class="modal-body">

                                <div
                                    v-if="detailsLoading"
                                    class="alert alert-info"
                                >
                                    Loading booking details...
                                </div>

                                <div
                                    v-else-if="detailsError"
                                    class="alert alert-danger"
                                >
                                    {{ detailsError }}
                                </div>

                                <div v-else-if="selectedBooking">

                                    <h4>
                                        {{ selectedBooking.exam_name }}
                                    </h4>

                                    <p class="text-muted">

                                        {{ selectedBooking.course_code }}

                                        -

                                        {{ selectedBooking.course_name }}

                                    </p>

                                    <div class="row g-3">

                                        <div
                                            v-for="item in bookingDetailFields"
                                            :key="item.label"
                                            class="col-md-6"
                                        >

                                            <small class="text-muted">
                                                {{ item.label }}
                                            </small>

                                            <div class="fw-semibold">
                                                {{ item.value }}
                                            </div>

                                        </div>

                                    </div>

                                    <hr />

                                    <h6>Examination Instructions</h6>

                                    <p style="white-space: pre-wrap;">

                                        {{ selectedBooking.exam_description ||
                                           'No additional instructions provided.' }}

                                    </p>

                                    <div
                                        v-if="
                                            selectedBooking.booking_status
                                            === 'Booked'
                                        "
                                        class="alert alert-info"
                                    >

                                        {{ selectedBooking.cancellation_message }}

                                    </div>

                                    <a
                                        v-if="
                                            selectedBooking.booking_status
                                            === 'Booked' &&
                                            isSafeLink(
                                                selectedBooking.meeting_link
                                            )
                                        "
                                        :href="selectedBooking.meeting_link"
                                        target="_blank"
                                        rel="noopener noreferrer"
                                        class="btn btn-gradex"
                                    >
                                        Open Meeting Link
                                    </a>

                                </div>

                            </div>

                            <div class="modal-footer">

                                <button
                                    class="btn btn-secondary"
                                    @click="closeDetails"
                                >
                                    Close
                                </button>

                                <button
                                    v-if="selectedBooking?.can_cancel"
                                    class="btn btn-danger"
                                    @click="cancelFromDetails"
                                >
                                    Cancel Booking
                                </button>

                            </div>

                        </div>

                    </div>

                </div>

                <!-- Cancellation Confirmation Modal -->

                <div
                    v-if="showCancelModal"
                    class="modal d-block"
                    tabindex="-1"
                    role="dialog"
                    aria-modal="true"
                    aria-label="Confirm booking cancellation"
                    style="background: rgba(0, 0, 0, 0.5);"
                    @click.self="closeCancellation"
                    @keydown.esc="closeCancellation"
                >

                    <div class="modal-dialog modal-dialog-centered">

                        <div class="modal-content">

                            <div class="modal-header">

                                <h5 class="modal-title">
                                    Confirm Cancellation
                                </h5>

                                <button
                                    type="button"
                                    class="btn-close"
                                    :disabled="cancelling"
                                    @click="closeCancellation"
                                ></button>

                            </div>

                            <div class="modal-body">

                                <div
                                    v-if="cancelError"
                                    class="alert alert-danger"
                                >
                                    {{ cancelError }}
                                </div>

                                <div v-if="bookingToCancel">

                                    <p>

                                        Are you sure you want to cancel
                                        this examination booking?

                                    </p>

                                    <div class="bg-light rounded p-3 mb-3">

                                        <h6>
                                            {{ bookingToCancel.exam_name }}
                                        </h6>

                                        <div>

                                            Booking #{{ bookingToCancel.id }}

                                        </div>

                                        <div>

                                            Date:

                                            {{ formatDate(
                                                bookingToCancel.slot_date
                                            ) }}

                                        </div>

                                        <div>

                                            Time:

                                            {{ formatTime(
                                                bookingToCancel.slot_time
                                            ) }}

                                            IST

                                        </div>

                                    </div>

                                    <div class="alert alert-warning mb-0">

                                        Your reserved seat will be released.

                                        Rebooking will depend on availability
                                        and booking eligibility.

                                    </div>

                                </div>

                            </div>

                            <div class="modal-footer">

                                <button
                                    class="btn btn-secondary"
                                    :disabled="cancelling"
                                    @click="closeCancellation"
                                >
                                    Keep Booking
                                </button>

                                <button
                                    class="btn btn-danger"
                                    :disabled="cancelling"
                                    @click="confirmCancellation"
                                >

                                    {{ cancelling
                                        ? 'Cancelling...'
                                        : 'Confirm Cancellation' }}

                                </button>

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

    name: 'StudentMyBookings',

    components: {
        Navbar,
        Sidebar
    },

    data() {

        return {

            bookings: [],

            statistics: {},

            search: '',

            bookingStatusFilter: '',

            scheduleStatusFilter: '',

            scheduleStatuses: [

                'Upcoming',

                'Ongoing',

                'Awaiting Completion',

                'Completed',

                'Cancelled',

                'Unavailable'

            ],

            loading: false,

            loadFailed: false,

            errorMessage: '',

            successMessage: '',

            showDetailsModal: false,

            selectedBooking: null,

            detailsLoading: false,

            detailsError: '',

            detailsRequestId: 0,

            showCancelModal: false,

            bookingToCancel: null,

            cancelling: false,

            cancelError: ''

        }

    },

    computed: {

        // Booking Statistics

        statisticsCards() {

            return [

                {
                    title: 'Total Bookings',
                    value: this.statistics.total_bookings || 0,
                    color: 'text-dark'
                },

                {
                    title: 'Active Bookings',
                    value: this.statistics.active_bookings || 0,
                    color: 'text-primary'
                },

                {
                    title: 'Upcoming',
                    value: this.statistics.upcoming_bookings || 0,
                    color: 'text-primary'
                },

                {
                    title: 'Ongoing',
                    value: this.statistics.ongoing_bookings || 0,
                    color: 'text-success'
                },

                {
                    title: 'Awaiting Completion',
                    value: this.statistics.awaiting_completion || 0,
                    color: 'text-warning'
                },

                {
                    title: 'Completed',
                    value: this.statistics.completed_bookings || 0,
                    color: 'text-success'
                },

                {
                    title: 'Cancelled',
                    value: this.statistics.cancelled_bookings || 0,
                    color: 'text-danger'
                },

                {
                    title: 'Cancellable',
                    value: this.statistics.cancellable_bookings || 0,
                    color: 'text-secondary'
                }

            ]

        },


        // Individual Booking Detail Fields

        bookingDetailFields() {

            const booking = this.selectedBooking

            if (!booking) {

                return []

            }

            return [

                {
                    label: 'Booking ID',
                    value: `#${booking.id}`
                },

                {
                    label: 'Slot ID',
                    value: `#${booking.slot_id}`
                },

                {
                    label: 'Examination Type',
                    value: booking.exam_type
                },

                {
                    label: 'Examiner',
                    value: booking.examiner_name
                },

                {
                    label: 'Examination Date',
                    value: this.formatDate(booking.slot_date)
                },

                {
                    label: 'Examination Time (IST)',
                    value:
                        this.formatTime(booking.slot_time) +
                        ' - ' +
                        this.formatTime(booking.end_time)
                },

                {
                    label: 'Duration',
                    value: `${booking.duration} minutes`
                },

                {
                    label: 'Maximum Marks',
                    value: booking.max_marks
                },

                {
                    label: 'Booking Status',
                    value: booking.booking_status
                },

                {
                    label: 'Schedule Status',
                    value: booking.schedule_status
                },

                {
                    label: 'Evaluation Status',
                    value: booking.evaluation_status
                },

                {
                    label: 'Booked On (IST)',
                    value: this.formatUtcDateTime(
                        booking.booking_date
                    )
                },

                {
                    label: 'Cancellation Deadline (IST)',
                    value: this.formatLocalDateTime(
                        booking.booking_deadline
                    )
                }

            ]

        }

    },

    async mounted() {

        await this.loadBookings()

        // Open a particular booking when navigating
        // from Dashboard or Examination Details

        const bookingId = this.$route.query.booking_id

        if (

            bookingId &&

            /^[1-9]\d*$/.test(String(bookingId))

        ) {

            await this.viewBookingDetails(bookingId)

        }

    },

    watch: {

        '$route.query.booking_id'(bookingId) {

            if (

                bookingId &&

                /^[1-9]\d*$/.test(String(bookingId))

            ) {

                this.viewBookingDetails(bookingId)

            }

        }

    },

    beforeUnmount() {

        this.detailsRequestId++

    },

    methods: {

        // Retrieve Student Bookings

        async loadBookings() {

            if (this.loading) {

                return

            }

            this.loading = true

            this.loadFailed = false

            this.errorMessage = ''

            const params = {}

            if (this.search) {

                params.search = this.search

            }

            if (this.bookingStatusFilter) {

                params.booking_status = this.bookingStatusFilter

            }

            if (this.scheduleStatusFilter) {

                params.schedule_status = this.scheduleStatusFilter

            }

            try {

                const response = await api.get(

                    '/student/bookings',

                    { params }

                )

                this.bookings = response.data.bookings

                this.statistics = response.data.statistics

            }

            catch (error) {

                this.bookings = []

                this.statistics = {}

                this.loadFailed = true

                if (!this.handleAuthError(error)) {

                    this.errorMessage =

                        error.response?.data?.message ||

                        'Unable to retrieve bookings.'

                }

            }

            finally {

                this.loading = false

            }

        },


        // Reset Filters

        async resetFilters() {

            if (this.loading || this.cancelling) {

                return

            }

            this.search = ''

            this.bookingStatusFilter = ''

            this.scheduleStatusFilter = ''

            await this.loadBookings()

        },


        // Retrieve Individual Booking

        async viewBookingDetails(bookingId) {

            if (this.cancelling) {

                return

            }

            const requestId = ++this.detailsRequestId

            this.showDetailsModal = true

            this.detailsLoading = true

            this.detailsError = ''

            this.selectedBooking = null

            try {

                const response = await api.get(

                    `/student/bookings/${bookingId}`

                )

                if (requestId !== this.detailsRequestId) {

                    return

                }

                this.selectedBooking = response.data

            }

            catch (error) {

                if (requestId !== this.detailsRequestId) {

                    return

                }

                if (!this.handleAuthError(error)) {

                    this.detailsError =

                        error.response?.data?.message ||

                        'Unable to retrieve booking details.'

                }

            }

            finally {

                if (requestId === this.detailsRequestId) {

                    this.detailsLoading = false

                }

            }

        },


        // Close Booking Details

        closeDetails() {

            this.detailsRequestId++

            this.showDetailsModal = false

            this.selectedBooking = null

            this.detailsLoading = false

            this.detailsError = ''

        },


        // Open Cancellation Confirmation

        openCancellation(booking) {

            if (!booking.can_cancel || this.cancelling) {

                return

            }

            this.bookingToCancel = booking

            this.cancelError = ''

            this.showCancelModal = true

        },


        // Cancel from Booking Details Modal

        cancelFromDetails() {

            const booking = this.selectedBooking

            if (!booking?.can_cancel) {

                return

            }

            this.closeDetails()

            this.openCancellation(booking)

        },


        // Close Cancellation Confirmation

        closeCancellation() {

            if (this.cancelling) {

                return

            }

            this.showCancelModal = false

            this.bookingToCancel = null

            this.cancelError = ''

        },


        // Confirm Booking Cancellation

        async confirmCancellation() {

            if (!this.bookingToCancel || this.cancelling) {

                return

            }

            this.cancelling = true

            this.cancelError = ''

            this.successMessage = ''

            this.errorMessage = ''

            const bookingId = this.bookingToCancel.id

            try {

                const response = await api.patch(

                    `/student/bookings/${bookingId}/cancel`

                )

                this.successMessage = response.data.message

                this.showCancelModal = false

                this.bookingToCancel = null

                await this.loadBookings()

                window.scrollTo({

                    top: 0,

                    behavior: 'smooth'

                })

            }

            catch (error) {

                if (!this.handleAuthError(error)) {

                    this.cancelError =

                        error.response?.data?.message ||

                        'Unable to cancel booking. Please try again.'

                    if (error.response?.status === 409) {

                        await this.loadBookings()

                    }

                }

            }

            finally {

                this.cancelling = false

            }

        },


        // Booking Status Badge

        statusClass(status) {

            const classes = {

                'Booked': 'bg-primary',

                'Upcoming': 'bg-primary',

                'Ongoing': 'bg-success',

                'Awaiting Completion': 'bg-warning text-dark',

                'Completed': 'bg-success',

                'Cancelled': 'bg-danger',

                'Unavailable': 'bg-secondary'

            }

            return classes[status] || 'bg-secondary'

        },


        // Navigate to Examinations

        browseExaminations() {

            this.$router.push('/student/examinations')

        },


        // Navigate to Results

        viewResults(bookingId) {

            const destination = {

                path: '/student/results',

                query: {

                    booking_id: bookingId

                }

            }

            const route = this.$router.resolve(destination)

            if (route.matched.length === 0) {

                this.errorMessage =

                    'The Results page will be available ' +

                    'in the next milestone.'

                window.scrollTo({

                    top: 0,

                    behavior: 'smooth'

                })

                return

            }

            this.$router.push(destination)

        },


        // Validate Meeting Link

        isSafeLink(value) {

            if (!value) {

                return false

            }

            try {

                const url = new URL(value)

                return ['http:', 'https:'].includes(

                    url.protocol

                )

            }

            catch {

                return false

            }

        },


        // Format Date

        formatDate(value) {

            if (!value) {

                return '-'

            }

            const [year, month, day] = value.split('-')

            return `${day}/${month}/${year}`

        },


        // Format Time

        formatTime(value) {

            return value ? value.substring(0, 5) : '-'

        },


        // Format Local Examination DateTime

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


        // Convert Stored UTC Timestamp to IST

        formatUtcDateTime(value) {

            if (!value) {

                return '-'

            }

            const hasTimezone =

                /(?:Z|[+-]\d{2}:\d{2})$/i.test(value)

            const timestamp = new Date(

                hasTimezone ? value : value + 'Z'

            )

            if (Number.isNaN(timestamp.getTime())) {

                return '-'

            }

            return new Intl.DateTimeFormat(

                'en-IN',

                {

                    timeZone: 'Asia/Kolkata',

                    day: '2-digit',

                    month: '2-digit',

                    year: 'numeric',

                    hour: '2-digit',

                    minute: '2-digit',

                    hour12: false

                }

            ).format(timestamp)

        },


        // Handle Authentication Errors

        handleAuthError(error) {

            const status = error.response?.status

            if ([401, 403, 422].includes(status)) {

                sessionStorage.removeItem('token')

                sessionStorage.removeItem('role')

                this.$router.replace('/')

                return true

            }

            return false

        }

    }

}

</script>
