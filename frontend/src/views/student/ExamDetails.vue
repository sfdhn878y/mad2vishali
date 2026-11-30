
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

                        <button
                            class="btn btn-outline-secondary btn-sm mb-3"
                            @click="goBack"
                        >
                            Back to Examinations
                        </button>

                        <h2 class="gradex-page-title">
                            Examination Details
                        </h2>

                        <p class="text-muted mb-0">
                            View examination information and
                            available slot schedules.
                        </p>

                    </div>

                    <button
                        class="btn btn-gradex"
                        :disabled="loading || slotsLoading"
                        @click="loadPage"
                    >
                        Refresh Details
                    </button>

                </div>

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
                    Loading examination details...
                </div>

                <!-- Examination Not Found -->

                <div
                    v-else-if="!details"
                    class="card gradex-card p-5 text-center"
                >

                    <h5>Examination Unavailable</h5>

                    <p class="text-muted">
                        Unable to retrieve this examination.
                    </p>

                    <button
                        class="btn btn-gradex align-self-center"
                        @click="goBack"
                    >
                        Browse Examinations
                    </button>

                </div>

                <!-- Examination Details -->

                <div v-else>

                    <div class="card gradex-card p-4 mb-4">

                        <div class="d-flex flex-wrap
                                    justify-content-between
                                    align-items-start gap-2">

                            <div>

                                <h3 class="mb-2">
                                    {{ examination.exam_name }}
                                </h3>

                                <p class="text-muted">

                                    {{ examination.course_code }}

                                    -

                                    {{ examination.course_name }}

                                </p>

                            </div>

                            <span
                                class="badge"
                                :class="bookingStatusClass(
                                    examination.booking_status
                                )"
                            >
                                {{ examination.booking_status }}
                            </span>

                        </div>

                        <hr />

                        <!-- Basic Information -->

                        <div class="row g-4">

                            <div class="col-sm-6 col-lg-4">

                                <small class="text-muted">
                                    Examination Type
                                </small>

                                <div class="fw-semibold">
                                    {{ examination.exam_type }}
                                </div>

                            </div>

                            <div class="col-sm-6 col-lg-4">

                                <small class="text-muted">
                                    Duration
                                </small>

                                <div class="fw-semibold">
                                    {{ examination.duration }} minutes
                                </div>

                            </div>

                            <div class="col-sm-6 col-lg-4">

                                <small class="text-muted">
                                    Maximum Marks
                                </small>

                                <div class="fw-semibold">
                                    {{ examination.max_marks }}
                                </div>

                            </div>

                            <div class="col-sm-6 col-lg-4">

                                <small class="text-muted">
                                    Examiner
                                </small>

                                <div class="fw-semibold">
                                    {{ details.examiner.name }}
                                </div>

                            </div>

                            <div class="col-sm-6 col-lg-4">

                                <small class="text-muted">
                                    Department
                                </small>

                                <div class="fw-semibold">
                                    {{ details.examiner.department || '-' }}
                                </div>

                            </div>

                            <div class="col-sm-6 col-lg-4">

                                <small class="text-muted">
                                    Examination Status
                                </small>

                                <div class="fw-semibold">
                                    {{ examination.status }}
                                </div>

                            </div>

                            <div class="col-md-6">

                                <small class="text-muted">
                                    Examination Start Date
                                </small>

                                <div>
                                    {{ formatDate(
                                        examination.exam_start_date
                                    ) }}
                                </div>

                            </div>

                            <div class="col-md-6">

                                <small class="text-muted">
                                    Examination End Date
                                </small>

                                <div>
                                    {{ formatDate(
                                        examination.exam_end_date
                                    ) }}
                                </div>

                            </div>

                            <div class="col-md-6">

                                <small class="text-muted">
                                    Booking Opens (IST)
                                </small>

                                <div>
                                    {{ formatDateTime(
                                        examination.booking_start_time
                                    ) }}
                                </div>

                            </div>

                            <div class="col-md-6">

                                <small class="text-muted">
                                    Booking Deadline (IST)
                                </small>

                                <div>
                                    {{ formatDateTime(
                                        examination.booking_end_time
                                    ) }}
                                </div>

                            </div>

                        </div>

                        <hr />

                        <!-- Instructions -->

                        <h5>Examination Instructions</h5>

                        <p
                            class="mb-0"
                            style="white-space: pre-wrap;"
                        >
                            {{ details.instructions ||
                               'No additional instructions provided.' }}
                        </p>

                    </div>

                    <!-- Course Information -->

                    <div class="card gradex-card p-4 mb-4">

                        <h5 class="mb-3">
                            Course Information
                        </h5>

                        <div class="row g-3">

                            <div class="col-md-6">

                                <small class="text-muted">
                                    Course Code
                                </small>

                                <div class="fw-semibold">
                                    {{ details.course.course_code }}
                                </div>

                            </div>

                            <div class="col-md-6">

                                <small class="text-muted">
                                    Course Name
                                </small>

                                <div class="fw-semibold">
                                    {{ details.course.course_name }}
                                </div>

                            </div>

                            <div class="col-12">

                                <small class="text-muted">
                                    Course Description
                                </small>

                                <p class="mb-0">

                                    {{ details.course.course_description ||
                                       'No description provided.' }}

                                </p>

                            </div>

                        </div>

                    </div>

                    <!-- Existing Booking -->

                    <div
                        v-if="details.existing_booking"
                        class="card gradex-card p-4 mb-4"
                    >

                        <h5 class="mb-3">
                            Your Existing Booking
                        </h5>

                        <div class="alert alert-info">

                            {{ examination.booking_message }}

                        </div>

                        <div class="row g-3">

                            <div class="col-md-6">

                                <small class="text-muted">
                                    Booking ID
                                </small>

                                <div>
                                    #{{ details.existing_booking.id }}
                                </div>

                            </div>

                            <div class="col-md-6">

                                <small class="text-muted">
                                    Booking Status
                                </small>

                                <div>
                                    {{ details.existing_booking.booking_status }}
                                </div>

                            </div>

                            <div class="col-md-6">

                                <small class="text-muted">
                                    Examination Date
                                </small>

                                <div>
                                    {{ formatDate(
                                        details.existing_booking.slot_date
                                    ) }}
                                </div>

                            </div>

                            <div class="col-md-6">

                                <small class="text-muted">
                                    Examination Time (IST)
                                </small>

                                <div>

                                    {{ formatTime(
                                        details.existing_booking.slot_time
                                    ) }}

                                    -

                                    {{ formatTime(
                                        details.existing_booking.end_time
                                    ) }}

                                </div>

                            </div>

                            <div class="col-md-6">

                                <small class="text-muted">
                                    Examiner
                                </small>

                                <div>
                                    {{ details.existing_booking.examiner_name }}
                                </div>

                            </div>

                        </div>

                        <div class="d-flex flex-wrap gap-2 mt-3">

                            <button
                                class="btn btn-gradex"
                                @click="viewBooking"
                            >
                                View My Booking
                            </button>

                            <a
                                v-if="
                                    details.existing_booking.booking_status
                                    === 'Booked' &&
                                    isSafeLink(
                                        details.existing_booking.meeting_link
                                    )
                                "
                                :href="details.existing_booking.meeting_link"
                                target="_blank"
                                rel="noopener noreferrer"
                                class="btn btn-outline-primary"
                            >
                                Open Meeting Link
                            </a>

                        </div>

                    </div>

                    <!-- Evaluation Pattern -->

                    <div class="card gradex-card p-4 mb-4">

                        <h5>Evaluation Pattern</h5>

                        <p class="text-muted small">

                            Marks and weightage distribution
                            for this examination.

                        </p>

                        <div
                            v-if="details.rubric.length === 0"
                            class="alert alert-warning mb-0"
                        >
                            Evaluation pattern is not available yet.
                        </div>

                        <div v-else>

                            <div class="table-responsive">

                                <table class="table table-bordered
                                              gradex-table mb-3">

                                    <thead>

                                        <tr>

                                            <th>Criterion</th>

                                            <th>Maximum Marks</th>

                                            <th>Weightage</th>

                                        </tr>

                                    </thead>

                                    <tbody>

                                        <tr
                                            v-for="criterion in details.rubric"
                                            :key="criterion.criterion_number"
                                        >

                                            <td>

                                                Criterion

                                                {{ criterion.criterion_number }}

                                            </td>

                                            <td>
                                                {{ criterion.marks }}
                                            </td>

                                            <td>
                                                {{ criterion.weightage }}%
                                            </td>

                                        </tr>

                                    </tbody>

                                    <tfoot>

                                        <tr class="fw-bold">

                                            <td>Total</td>

                                            <td>
                                                {{ details.total_rubric_marks }}
                                            </td>

                                            <td>
                                                {{ details.total_rubric_weightage }}%
                                            </td>

                                        </tr>

                                    </tfoot>

                                </table>

                            </div>

                            <div
                                v-if="!details.rubric_complete"
                                class="alert alert-warning"
                            >
                                Evaluation configuration is incomplete.
                            </div>

                            <small class="text-muted">

                                Actual examination questions are
                                not displayed before the examination.

                            </small>

                        </div>

                    </div>

                    <!-- Examination Slots -->

                    <section id="examination-slots">

                        <div class="d-flex flex-wrap
                                    justify-content-between
                                    align-items-center gap-2 mb-3">

                            <div>

                                <h4 class="mb-1">
                                    Examination Slots
                                </h4>

                                <p class="text-muted mb-0">
                                    All examination timings are in IST.
                                </p>

                            </div>

                            <button
                                class="btn btn-outline-primary"
                                :disabled="slotsLoading"
                                @click="loadSlots"
                            >
                                Refresh Slots
                            </button>

                        </div>

                        <!-- Slot Statistics -->

                        <div
                            v-if="slotData"
                            class="row g-3 mb-4"
                        >

                            <div
                                v-for="stat in slotStatistics"
                                :key="stat.title"
                                class="col-6 col-xl-4"
                            >

                                <div class="card gradex-card p-3 h-100">

                                    <p class="text-muted small mb-2">
                                        {{ stat.title }}
                                    </p>

                                    <h3
                                        class="mb-0"
                                        :class="stat.color"
                                    >
                                        {{ slotsLoading ? '-' : stat.value }}
                                    </h3>

                                </div>

                            </div>

                        </div>

                        <!-- Examination Booking Eligibility -->

                        <div
                            v-if="slotData"
                            class="alert"
                            :class="
                                slotData.can_book_exam
                                ? 'alert-success'
                                : 'alert-warning'
                            "
                        >
                            {{ slotData.booking_message }}
                        </div>

                        <!-- Slot Filters -->

                        <div class="card gradex-card p-4 mb-4">

                            <h5 class="mb-3">
                                Filter Examination Slots
                            </h5>

                            <form @submit.prevent="loadSlots">

                                <div class="row g-3">

                                    <div class="col-md-6">

                                        <label class="form-label">
                                            Examination Date
                                        </label>

                                        <select
                                            class="form-select"
                                            v-model="dateFilter"
                                        >

                                            <option value="">
                                                All Dates
                                            </option>

                                            <option
                                                v-for="slotDate in availableDates"
                                                :key="slotDate"
                                                :value="slotDate"
                                            >
                                                {{ formatDate(slotDate) }}
                                            </option>

                                        </select>

                                    </div>

                                    <div class="col-md-6">

                                        <label class="form-label">
                                            Slot Status
                                        </label>

                                        <select
                                            class="form-select"
                                            v-model="statusFilter"
                                        >

                                            <option value="">
                                                All Slot Statuses
                                            </option>

                                            <option value="Available">
                                                Available
                                            </option>

                                            <option value="Full">
                                                Full
                                            </option>

                                            <option value="Expired">
                                                Expired
                                            </option>

                                            <option value="Unavailable">
                                                Unavailable
                                            </option>

                                        </select>

                                    </div>

                                    <div class="col-12">

                                        <div class="d-flex gap-2">

                                            <button
                                                type="submit"
                                                class="btn btn-gradex"
                                                :disabled="slotsLoading"
                                            >
                                                Apply Filters
                                            </button>

                                            <button
                                                type="button"
                                                class="btn btn-outline-secondary"
                                                :disabled="slotsLoading"
                                                @click="resetSlotFilters"
                                            >
                                                Reset Filters
                                            </button>

                                        </div>

                                    </div>

                                </div>

                            </form>

                        </div>

                        <!-- Slot Loading State -->

                        <div
                            v-if="slotsLoading"
                            class="alert alert-info"
                        >
                            Loading examination slots...
                        </div>

                        <!-- Slot Error -->

                        <div
                            v-else-if="slotsError"
                            class="alert alert-danger"
                        >

                            {{ slotsError }}

                            <button
                                class="btn btn-outline-danger btn-sm ms-2"
                                @click="loadSlots"
                            >
                                Retry
                            </button>

                        </div>

                        <!-- Slot Records -->

                        <div v-else-if="slotData">

                            <p class="text-muted small">

                                Showing {{ slotData.matching_slots }}

                                examination slot(s).

                            </p>

                            <!-- Empty State -->

                            <div
                                v-if="slotData.slots.length === 0"
                                class="card gradex-card p-5 text-center"
                            >

                                <h5>No Examination Slots Found</h5>

                                <p class="text-muted">

                                    No slots match the selected filters,
                                    or the examiner has not created slots yet.

                                </p>

                                <button
                                    class="btn btn-outline-primary
                                           align-self-center"
                                    @click="resetSlotFilters"
                                >
                                    Clear Filters
                                </button>

                            </div>

                            <!-- Slot Cards -->

                            <div
                                v-else
                                class="row g-3"
                            >

                                <div
                                    v-for="slot in slotData.slots"
                                    :key="slot.id"
                                    class="col-lg-6"
                                >

                                    <div class="card gradex-card p-4 h-100">

                                        <div class="d-flex flex-wrap
                                                    justify-content-between
                                                    align-items-center gap-2">

                                            <h5 class="mb-0">

                                                {{ formatTime(slot.slot_time) }}

                                                -

                                                {{ formatTime(slot.end_time) }}

                                            </h5>

                                            <span
                                                class="badge"
                                                :class="slotStatusClass(slot.status)"
                                            >
                                                {{ slot.status }}
                                            </span>

                                        </div>

                                        <p class="text-muted mt-2">

                                            {{ formatDate(slot.slot_date) }}

                                            | IST

                                        </p>

                                        <hr />

                                        <div class="row g-3 mb-3">

                                            <div class="col-6">

                                                <small class="text-muted">
                                                    Slot ID
                                                </small>

                                                <div>
                                                    #{{ slot.id }}
                                                </div>

                                            </div>

                                            <div class="col-6">

                                                <small class="text-muted">
                                                    Duration
                                                </small>

                                                <div>
                                                    {{ slot.duration }} minutes
                                                </div>

                                            </div>

                                            <div class="col-12">

                                                <small class="text-muted">
                                                    Examiner
                                                </small>

                                                <div class="fw-semibold">
                                                    {{ slot.examiner_name }}
                                                </div>

                                            </div>

                                        </div>

                                        <!-- Capacity Information -->

                                        <div class="bg-light rounded p-3 mb-3">

                                            <div class="row text-center mb-3">

                                                <div class="col-4">

                                                    <small class="text-muted">
                                                        Capacity
                                                    </small>

                                                    <h5 class="mt-2 mb-0">
                                                        {{ slot.capacity }}
                                                    </h5>

                                                </div>

                                                <div class="col-4">

                                                    <small class="text-muted">
                                                        Occupied
                                                    </small>

                                                    <h5 class="mt-2 mb-0">
                                                        {{ slot.booked_count }}
                                                    </h5>

                                                </div>

                                                <div class="col-4">

                                                    <small class="text-muted">
                                                        Remaining
                                                    </small>

                                                    <h5
                                                        class="mt-2 mb-0"
                                                        :class="
                                                            slot.available_seats > 0
                                                            ? 'text-success'
                                                            : 'text-danger'
                                                        "
                                                    >
                                                        {{ slot.available_seats }}
                                                    </h5>

                                                </div>

                                            </div>

                                            <!-- Occupancy Progress Bar -->

                                            <div
                                                class="progress"
                                                style="height: 10px;"
                                            >

                                                <div
                                                    class="progress-bar"
                                                    role="progressbar"
                                                    :class="
                                                        slot.available_seats === 0
                                                        ? 'bg-danger'
                                                        : 'bg-primary'
                                                    "
                                                    :style="{
                                                        width:
                                                        occupancyPercentage(slot)
                                                        + '%'
                                                    }"
                                                    :aria-valuenow="
                                                        occupancyPercentage(slot)
                                                    "
                                                    aria-valuemin="0"
                                                    aria-valuemax="100"
                                                    aria-label="Seat occupancy"
                                                ></div>

                                            </div>

                                            <small class="text-muted d-block mt-2">

                                                {{ occupancyPercentage(slot) }}%

                                                occupied

                                            </small>

                                        </div>

                                        <!-- Existing Slot Booking -->

                                        <div
                                            v-if="slot.is_my_booking"
                                            class="alert alert-info small"
                                        >

                                            This is your booked examination slot.

                                        </div>

                                        <!-- Booking Eligibility -->

                                        <div
                                            v-else
                                            class="alert small"
                                            :class="
                                                slot.can_book
                                                ? 'alert-success'
                                                : 'alert-warning'
                                            "
                                        >
                                            {{ slot.booking_message }}
                                        </div>

                                        <!-- Slot Actions -->

                                        <div class="mt-auto">

                                            <button
                                                v-if="slot.is_my_booking"
                                                class="btn btn-outline-primary"
                                                @click="viewBooking"
                                            >
                                                View My Booking
                                            </button>

                                            <button
                                                v-else-if="slot.can_book"
                                                class="btn btn-gradex"
                                                @click="selectSlot(slot)"
                                            >
                                                Book Slot
                                            </button>

                                            <button
                                                v-else
                                                class="btn btn-secondary"
                                                disabled
                                            >
                                                {{ unavailableButtonText(slot) }}
                                            </button>

                                        </div>

                                    </div>

                                </div>

                            </div>

                        </div>

                    </section>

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

    name: 'StudentExamDetails',

    components: {
        Navbar,
        Sidebar
    },

    data() {

        return {

            details: null,

            slotData: null,

            availableDates: [],

            dateFilter: '',

            statusFilter: '',

            loading: false,

            slotsLoading: false,

            errorMessage: '',

            slotsError: '',

            infoMessage: '',

            pageRequestId: 0,

            slotRequestId: 0

        }

    },

    computed: {

        // Retrieve Examination ID from URL

        examId() {

            return this.$route.params.examId

        },


        // Retrieve Examination Information

        examination() {

            return this.details?.examination || {}

        },


        // Slot Statistics Cards

        slotStatistics() {

            if (!this.slotData) {

                return []

            }

            return [

                {

                    title: 'Total Slots',

                    value: this.slotData.total_slots,

                    color: 'text-dark'

                },

                {

                    title: 'Available Slots',

                    value: this.slotData.available_slots,

                    color: 'text-primary'

                },

                {

                    title: 'Bookable Slots',

                    value: this.slotData.bookable_slots,

                    color: 'text-success'

                },

                {

                    title: 'Full Slots',

                    value: this.slotData.full_slots,

                    color: 'text-danger'

                },

                {

                    title: 'Expired Slots',

                    value: this.slotData.expired_slots,

                    color: 'text-secondary'

                },

                {

                    title: 'Available Seats',

                    value: this.slotData.total_available_seats,

                    color: 'text-success'

                }

            ]

        }

    },

    watch: {

        // Reload when examination ID changes

        examId() {

            this.dateFilter = ''

            this.statusFilter = ''

            this.loadPage()

        }

    },

    mounted() {

        this.loadPage()

    },

    beforeUnmount() {

        // Ignore responses from unfinished requests

        this.pageRequestId++

        this.slotRequestId++

    },

    methods: {

        // Load Examination Details

        async loadPage() {

            const requestId = ++this.pageRequestId

            this.slotRequestId++

            this.loading = true

            this.slotsLoading = false

            this.errorMessage = ''

            this.slotsError = ''

            this.infoMessage = ''

            this.details = null

            this.slotData = null

            this.availableDates = []

            const examId = this.examId

            try {

                if (!/^[1-9]\d*$/.test(String(examId))) {

                    this.errorMessage = 'Invalid examination ID.'

                    return

                }

                const response = await api.get(

                    `/student/examinations/${examId}`

                )

                if (requestId !== this.pageRequestId) {

                    return

                }

                this.details = response.data

                await this.loadSlots()

            }

            catch (error) {

                if (requestId !== this.pageRequestId) {

                    return

                }

                this.details = null

                if (!this.handleAuthError(error)) {

                    this.errorMessage =

                        error.response?.data?.message ||

                        'Unable to retrieve examination details.'

                }

            }

            finally {

                if (requestId === this.pageRequestId) {

                    this.loading = false

                }

            }

        },


        // Load Examination Slots

        async loadSlots() {

            if (this.slotsLoading || !this.details) {

                return

            }

            const requestId = ++this.slotRequestId

            const examId = this.examId

            this.slotsLoading = true

            this.slotsError = ''

            this.infoMessage = ''

            const params = {}

            if (this.dateFilter) {

                params.slot_date = this.dateFilter

            }

            if (this.statusFilter) {

                params.status = this.statusFilter

            }

            try {

                const response = await api.get(

                    `/student/examinations/${examId}/slots`,

                    { params }

                )

                if (requestId !== this.slotRequestId) {

                    return

                }

                this.slotData = response.data

                this.availableDates =

                    response.data.available_dates || []

            }

            catch (error) {

                if (requestId !== this.slotRequestId) {

                    return

                }

                this.slotData = null

                if (!this.handleAuthError(error)) {

                    this.slotsError =

                        error.response?.data?.message ||

                        'Unable to retrieve examination slots.'

                }

            }

            finally {

                if (requestId === this.slotRequestId) {

                    this.slotsLoading = false

                }

            }

        },


        // Reset Slot Filters

        async resetSlotFilters() {

            if (this.slotsLoading) {

                return

            }

            this.dateFilter = ''

            this.statusFilter = ''

            await this.loadSlots()

        },


        // Calculate Occupancy Percentage

        occupancyPercentage(slot) {

            if (slot.capacity <= 0) {

                return 0

            }

            return Math.min(

                100,

                Math.max(

                    0,

                    Math.round(

                        slot.booked_count /

                        slot.capacity * 100

                    )

                )

            )

        },


        // Examination Booking Status

        bookingStatusClass(status) {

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


        // Slot Status

        slotStatusClass(status) {

            const classes = {

                'Available': 'bg-success',

                'Full': 'bg-danger',

                'Expired': 'bg-secondary',

                'Unavailable': 'bg-warning text-dark'

            }

            return classes[status] || 'bg-secondary'

        },


        // Disabled Booking Button Text

        unavailableButtonText(slot) {

            if (slot.status === 'Full') {

                return 'Slot Full'

            }

            if (slot.status === 'Expired') {

                return 'Slot Expired'

            }

            if (slot.status === 'Unavailable') {

                return 'Slot Unavailable'

            }

            return 'Booking Unavailable'

        },


        // Select Examination Slot

        selectSlot(slot) {

            if (!slot.can_book || this.slotsLoading) {

                return

            }

            // Actual booking will be implemented
            // in the next booking management module

            this.infoMessage =

                `Slot #${slot.id} selected for ` +

                `${this.formatDate(slot.slot_date)} at ` +

                `${this.formatTime(slot.slot_time)} IST. ` +

                'Booking confirmation will be available ' +

                'in the next milestone. No seat has been reserved.'

            window.scrollTo({

                top: 0,

                behavior: 'smooth'

            })

        },


        // Navigate to Existing Booking

        viewBooking() {

            const booking = this.details?.existing_booking

            if (!booking) {

                return

            }

            const destination = {

                path: '/student/bookings',

                query: {

                    booking_id: booking.id

                }

            }

            const route = this.$router.resolve(destination)

            if (route.matched.length === 0) {

                this.infoMessage =

                    'Booking management will be available ' +

                    'in the next milestone.'

                window.scrollTo({

                    top: 0,

                    behavior: 'smooth'

                })

                return

            }

            this.$router.push(destination)

        },


        // Navigate Back to Examinations

        goBack() {

            this.$router.push('/student/examinations')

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


        // Format Date and Time

        formatDateTime(value) {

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
