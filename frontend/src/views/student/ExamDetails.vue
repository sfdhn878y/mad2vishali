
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
                            Examination Details
                        </h2>

                        <p class="text-muted mb-0">
                            View examination information and book your slot.
                        </p>

                    </div>

                    <div class="d-flex flex-wrap gap-2">

                        <button
                            class="btn btn-outline-primary"
                            :disabled="loading || slotsLoading || bookingInProgress"
                            @click="loadPage"
                        >
                            Refresh
                        </button>

                        <button
                            class="btn btn-gradex"
                            @click="$router.push('/student/examinations')"
                        >
                            Back to Examinations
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

                <!-- Loading State -->

                <div
                    v-if="loading"
                    class="alert alert-info"
                >
                    Loading examination details...
                </div>

                <!-- Failed Request -->

                <div
                    v-else-if="loadFailed"
                    class="card gradex-card p-5 text-center"
                >

                    <h5>Unable to Load Examination</h5>

                    <p class="text-muted">
                        The examination may be unavailable.
                    </p>

                    <button
                        class="btn btn-gradex align-self-center"
                        @click="loadPage"
                    >
                        Retry
                    </button>

                </div>

                <!-- Examination Details -->

                <div v-else-if="examination">

                    <div class="card gradex-card p-4 mb-4">

                        <div class="d-flex flex-wrap
                                    justify-content-between
                                    align-items-start gap-3">

                            <div>

                                <h3 class="mb-2">
                                    {{ examination.exam_name }}
                                </h3>

                                <p class="text-muted mb-2">

                                    {{ examination.course_code }}

                                    -

                                    {{ examination.course_name }}

                                </p>

                                <span class="badge bg-primary me-2">
                                    {{ examination.exam_type }}
                                </span>

                                <span
                                    class="badge"
                                    :class="statusClass(
                                        examination.booking_status
                                    )"
                                >
                                    {{ examination.booking_status }}
                                </span>

                            </div>

                            <button
                                v-if="existingBookingId"
                                class="btn btn-gradex"
                                @click="viewMyBooking(existingBookingId)"
                            >
                                View My Booking
                            </button>

                        </div>

                        <hr />

                        <p style="white-space: pre-wrap;">

                            {{ examination.exam_description ||
                               'No examination description provided.' }}

                        </p>

                        <div class="row g-4">

                            <div class="col-6 col-lg-3">

                                <small class="text-muted">
                                    Duration
                                </small>

                                <h5 class="mt-1">
                                    {{ examination.duration }} minutes
                                </h5>

                            </div>

                            <div class="col-6 col-lg-3">

                                <small class="text-muted">
                                    Maximum Marks
                                </small>

                                <h5 class="mt-1">
                                    {{ examination.max_marks }}
                                </h5>

                            </div>

                            <div class="col-6 col-lg-3">

                                <small class="text-muted">
                                    Examiner
                                </small>

                                <h5 class="mt-1">
                                    {{ examination.examiner_name }}
                                </h5>

                            </div>

                            <div class="col-6 col-lg-3">

                                <small class="text-muted">
                                    Available Slots
                                </small>

                                <h5 class="mt-1 text-success">
                                    {{ examination.available_slots ?? 0 }}
                                </h5>

                            </div>

                        </div>

                    </div>

                    <!-- Booking Eligibility -->

                    <div
                        class="alert mb-4"
                        :class="
                            examination.can_book
                            ? 'alert-success'
                            : 'alert-warning'
                        "
                    >

                        <h6 class="alert-heading">
                            Booking Information
                        </h6>

                        <p class="mb-0">

                            {{ examination.booking_message ||
                               examination.booking_status }}

                        </p>

                    </div>

                    <!-- Examination Timeline -->

                    <div class="card gradex-card p-4 mb-4">

                        <h5 class="mb-3">
                            Examination Timeline
                        </h5>

                        <div class="row g-4">

                            <div class="col-md-6">

                                <small class="text-muted">
                                    Booking Opens (IST)
                                </small>

                                <div class="fw-semibold">

                                    {{ formatDateTime(
                                        examination.booking_start_time
                                    ) }}

                                </div>

                            </div>

                            <div class="col-md-6">

                                <small class="text-muted">
                                    Booking Closes (IST)
                                </small>

                                <div class="fw-semibold">

                                    {{ formatDateTime(
                                        examination.booking_end_time
                                    ) }}

                                </div>

                            </div>

                            <div class="col-md-6">

                                <small class="text-muted">
                                    Examination Start Date
                                </small>

                                <div class="fw-semibold">

                                    {{ formatDate(
                                        examination.exam_start_date
                                    ) }}

                                </div>

                            </div>

                            <div class="col-md-6">

                                <small class="text-muted">
                                    Examination End Date
                                </small>

                                <div class="fw-semibold">

                                    {{ formatDate(
                                        examination.exam_end_date
                                    ) }}

                                </div>

                            </div>

                        </div>

                    </div>

                    <!-- Course and Examiner Information -->

                    <div class="row g-3 mb-4">

                        <!-- Course -->

                        <div class="col-lg-6">

                            <div class="card gradex-card p-4 h-100">

                                <h5 class="mb-3">
                                    Course Information
                                </h5>

                                <div class="mb-3">

                                    <small class="text-muted">
                                        Course Code
                                    </small>

                                    <div class="fw-semibold">

                                        {{ course?.course_code ||
                                           examination.course_code }}

                                    </div>

                                </div>

                                <div class="mb-3">

                                    <small class="text-muted">
                                        Course Name
                                    </small>

                                    <div class="fw-semibold">

                                        {{ course?.course_name ||
                                           examination.course_name }}

                                    </div>

                                </div>

                                <div>

                                    <small class="text-muted">
                                        Course Description
                                    </small>

                                    <p class="mb-0">

                                        {{ course?.course_description ||
                                           'No additional course description.' }}

                                    </p>

                                </div>

                            </div>

                        </div>

                        <!-- Examiner -->

                        <div class="col-lg-6">

                            <div class="card gradex-card p-4 h-100">

                                <h5 class="mb-3">
                                    Examiner Information
                                </h5>

                                <div class="mb-3">

                                    <small class="text-muted">
                                        Examiner Name
                                    </small>

                                    <div class="fw-semibold">

                                        {{ examiner?.name ||
                                           examiner?.examiner_name ||
                                           examination.examiner_name }}

                                    </div>

                                </div>

                                <div class="mb-3">

                                    <small class="text-muted">
                                        Department
                                    </small>

                                    <div>

                                        {{ examiner?.department ||
                                           'Not specified' }}

                                    </div>

                                </div>

                                <div>

                                    <small class="text-muted">
                                        Experience
                                    </small>

                                    <p class="mb-0">

                                        {{ examiner?.past_experience ||
                                           'Not specified' }}

                                    </p>

                                </div>

                            </div>

                        </div>

                    </div>

                    <!-- Examination Instructions -->

                    <div class="card gradex-card p-4 mb-4">

                        <h5 class="mb-3">
                            Examination Instructions
                        </h5>

                        <div v-if="Array.isArray(instructions)">

                            <ul class="mb-0">

                                <li
                                    v-for="(instruction, index) in instructions"
                                    :key="index"
                                    class="mb-2"
                                >
                                    {{ instruction }}
                                </li>

                            </ul>

                        </div>

                        <p
                            v-else
                            class="mb-0"
                            style="white-space: pre-wrap;"
                        >

                            {{ instructions ||
                               examination.exam_description ||
                               'No additional instructions provided.' }}

                        </p>

                    </div>

                    <!-- Examination Rubric -->

                    <div class="card gradex-card p-4 mb-4">

                        <div class="d-flex flex-wrap
                                    justify-content-between
                                    align-items-center gap-2 mb-3">

                            <h5 class="mb-0">
                                Examination Rubric
                            </h5>

                            <span
                                class="badge"
                                :class="
                                    rubricComplete
                                    ? 'bg-success'
                                    : 'bg-warning text-dark'
                                "
                            >

                                {{ rubricComplete
                                    ? 'Rubric Complete'
                                    : 'Rubric Pending' }}

                            </span>

                        </div>

                        <div class="row g-3 mb-4">

                            <div class="col-4">

                                <div class="bg-light rounded p-3">

                                    <small class="text-muted">
                                        Criteria
                                    </small>

                                    <h4 class="mb-0">
                                        {{ totalRubricQuestions }}
                                    </h4>

                                </div>

                            </div>

                            <div class="col-4">

                                <div class="bg-light rounded p-3">

                                    <small class="text-muted">
                                        Total Marks
                                    </small>

                                    <h4 class="mb-0">
                                        {{ totalRubricMarks }}
                                    </h4>

                                </div>

                            </div>

                            <div class="col-4">

                                <div class="bg-light rounded p-3">

                                    <small class="text-muted">
                                        Weightage
                                    </small>

                                    <h4 class="mb-0">
                                        {{ totalRubricWeightage }}%
                                    </h4>

                                </div>

                            </div>

                        </div>

                        <div
                            v-if="rubric.length === 0"
                            class="alert alert-info mb-0"
                        >
                            No rubric details are currently available.
                        </div>

                        <div
                            v-else
                            class="table-responsive"
                        >

                            <table class="table table-bordered gradex-table">

                                <thead>

                                    <tr>

                                        <th>S.No</th>

                                        <th>Evaluation Criteria</th>

                                        <th>Description</th>

                                        <th>Marks</th>

                                        <th>Weightage</th>

                                    </tr>

                                </thead>

                                <tbody>

                                    <tr
                                        v-for="(question, index) in rubric"
                                        :key="question.id ||
                                              question.question_id ||
                                              index"
                                    >

                                        <td>
                                            {{ index + 1 }}
                                        </td>

                                        <td>
                                            {{ question.question }}
                                        </td>

                                        <td>
                                            {{ question.description || '-' }}
                                        </td>

                                        <td>
                                            {{ question.marks ??
                                               question.max_marks }}
                                        </td>

                                        <td>
                                            {{ question.weightage }}%
                                        </td>

                                    </tr>

                                </tbody>

                            </table>

                        </div>

                    </div>

                    <!-- Examination Slots -->

                    <div class="card gradex-card p-4 mb-4">

                        <div class="d-flex flex-wrap
                                    justify-content-between
                                    align-items-center gap-2 mb-3">

                            <div>

                                <h5 class="mb-1">
                                    Examination Slots
                                </h5>

                                <p class="text-muted small mb-0">
                                    Select a suitable date and time.
                                </p>

                            </div>

                            <button
                                class="btn btn-outline-primary btn-sm"
                                :disabled="slotsLoading || bookingInProgress"
                                @click="loadSlots"
                            >
                                Refresh Slots
                            </button>

                        </div>

                        <!-- Slot Statistics -->

                        <div class="row g-3 mb-4">

                            <div
                                v-for="stat in slotStatistics"
                                :key="stat.title"
                                class="col-6 col-lg-3"
                            >

                                <div class="bg-light rounded p-3">

                                    <small class="text-muted">
                                        {{ stat.title }}
                                    </small>

                                    <h4
                                        class="mb-0"
                                        :class="stat.color"
                                    >
                                        {{ slotsLoading || slotsLoadFailed
                                            ? '-'
                                            : stat.value }}
                                    </h4>

                                </div>

                            </div>

                        </div>

                        <!-- Slot Filters -->

                        <form
                            class="row g-3 mb-4"
                            @submit.prevent="loadSlots"
                        >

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
                                        v-for="date in availableDates"
                                        :key="date"
                                        :value="date"
                                    >
                                        {{ formatDate(date) }}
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
                                        All Statuses
                                    </option>

                                    <option value="Available">
                                        Available
                                    </option>

                                    <option value="Full">
                                        Full
                                    </option>

                                </select>

                            </div>

                            <div class="col-12">

                                <div class="d-flex flex-wrap gap-2">

                                    <button
                                        type="submit"
                                        class="btn btn-gradex"
                                        :disabled="slotsLoading || bookingInProgress"
                                    >
                                        Apply Filters
                                    </button>

                                    <button
                                        type="button"
                                        class="btn btn-outline-secondary"
                                        :disabled="slotsLoading || bookingInProgress"
                                        @click="resetFilters"
                                    >
                                        Reset Filters
                                    </button>

                                </div>

                            </div>

                        </form>

                        <!-- Slot Errors -->

                        <div
                            v-if="slotsError"
                            class="alert alert-danger"
                        >
                            {{ slotsError }}
                        </div>

                        <!-- Slot Loading -->

                        <div
                            v-if="slotsLoading"
                            class="alert alert-info"
                        >
                            Loading examination slots...
                        </div>

                        <div
                            v-else-if="slotsLoadFailed"
                            class="text-center py-4"
                        >

                            <button
                                class="btn btn-gradex"
                                @click="loadSlots"
                            >
                                Retry Loading Slots
                            </button>

                        </div>

                        <!-- Empty Slots -->

                        <div
                            v-else-if="slots.length === 0"
                            class="text-center py-4"
                        >

                            <h5>No Slots Found</h5>

                            <p class="text-muted">

                                No examination slots match your
                                current selection.

                            </p>

                            <button
                                class="btn btn-outline-secondary"
                                @click="resetFilters"
                            >
                                Clear Filters
                            </button>

                        </div>

                        <!-- Available Slot Cards -->

                        <div v-else>

                            <p class="text-muted small">

                                Showing {{ slots.length }} slot(s)

                            </p>

                            <div class="row g-3">

                                <div
                                    v-for="slot in slots"
                                    :key="slot.id"
                                    class="col-lg-6"
                                >

                                    <div class="border rounded p-3 h-100
                                                d-flex flex-column">

                                        <div class="d-flex flex-wrap
                                                    justify-content-between
                                                    align-items-center gap-2">

                                            <h6 class="mb-0">
                                                Slot #{{ slot.id }}
                                            </h6>

                                            <span
                                                class="badge"
                                                :class="statusClass(
                                                    slot.status
                                                )"
                                            >
                                                {{ slot.status }}
                                            </span>

                                        </div>

                                        <hr />

                                        <div class="row g-3 mb-3">

                                            <div class="col-6">

                                                <small class="text-muted">
                                                    Examination Date
                                                </small>

                                                <div class="fw-semibold">

                                                    {{ formatDate(
                                                        slot.slot_date
                                                    ) }}

                                                </div>

                                            </div>

                                            <div class="col-6">

                                                <small class="text-muted">
                                                    Time (IST)
                                                </small>

                                                <div class="fw-semibold">

                                                    {{ formatTime(
                                                        slot.slot_time
                                                    ) }}

                                                    -

                                                    {{ formatTime(
                                                        slot.end_time
                                                    ) }}

                                                </div>

                                            </div>

                                            <div class="col-6">

                                                <small class="text-muted">
                                                    Examiner
                                                </small>

                                                <div>
                                                    {{ slot.examiner_name }}
                                                </div>

                                            </div>

                                            <div class="col-6">

                                                <small class="text-muted">
                                                    Duration
                                                </small>

                                                <div>

                                                    {{ slot.duration ||
                                                       examination.duration }}

                                                    minutes

                                                </div>

                                            </div>

                                            <div class="col-6">

                                                <small class="text-muted">
                                                    Total Capacity
                                                </small>

                                                <div class="fw-semibold">
                                                    {{ slot.capacity }}
                                                </div>

                                            </div>

                                            <div class="col-6">

                                                <small class="text-muted">
                                                    Remaining Seats
                                                </small>

                                                <div
                                                    class="fw-semibold"
                                                    :class="
                                                        slot.available_seats > 0
                                                        ? 'text-success'
                                                        : 'text-danger'
                                                    "
                                                >
                                                    {{ slot.available_seats }}
                                                </div>

                                            </div>

                                        </div>

                                        <!-- Capacity Progress Bar -->

                                        <div class="mb-3">

                                            <div class="d-flex
                                                        justify-content-between
                                                        small mb-1">

                                                <span class="text-muted">
                                                    Seat Occupancy
                                                </span>

                                                <span>

                                                    {{ occupiedSeats(slot) }}

                                                    /

                                                    {{ slot.capacity }}

                                                </span>

                                            </div>

                                            <div
                                                class="progress"
                                                style="height: 8px;"
                                            >

                                                <div
                                                    class="progress-bar"
                                                    :class="
                                                        slot.available_seats <= 0
                                                        ? 'bg-danger'
                                                        : 'bg-primary'
                                                    "
                                                    :style="{
                                                        width:
                                                        occupancyPercentage(slot)
                                                        + '%'
                                                    }"
                                                ></div>

                                            </div>

                                        </div>

                                        <!-- Booking Status Message -->

                                        <div
                                            v-if="slot.booking_message ||
                                                  slot.slot_message"
                                            class="alert small"
                                            :class="
                                                slot.can_book
                                                ? 'alert-success'
                                                : 'alert-secondary'
                                            "
                                        >

                                            {{ slot.booking_message ||
                                               slot.slot_message }}

                                        </div>

                                        <!-- Slot Actions -->

                                        <div class="mt-auto">

                                            <button
                                                v-if="isMyBookedSlot(slot)"
                                                class="btn btn-outline-primary w-100"
                                                @click="viewMyBooking(
                                                    existingBookingId ||
                                                    slot.existing_booking_id ||
                                                    slot.booking_id
                                                )"
                                            >
                                                View My Booking
                                            </button>

                                            <button
                                                v-else-if="slot.can_book"
                                                class="btn btn-gradex w-100"
                                                :disabled="
                                                    bookingInProgress ||
                                                    slotsLoading
                                                "
                                                @click="selectSlot(slot)"
                                            >
                                                Book Slot
                                            </button>

                                            <button
                                                v-else
                                                class="btn btn-secondary w-100"
                                                disabled
                                            >

                                                {{ slot.available_seats <= 0
                                                    ? 'Slot Full'
                                                    : 'Booking Unavailable' }}

                                            </button>

                                        </div>

                                    </div>

                                </div>

                            </div>

                        </div>

                    </div>

                </div>

                <!-- Booking Confirmation Modal -->

                <div
                    v-if="showBookingModal && selectedSlot && examination"
                    class="modal d-block"
                    tabindex="-1"
                    role="dialog"
                    aria-modal="true"
                    aria-label="Confirm examination booking"
                    style="background: rgba(0, 0, 0, 0.5);"
                    @click.self="closeBookingModal"
                    @keydown.esc="closeBookingModal"
                >

                    <div class="modal-dialog modal-dialog-centered">

                        <div class="modal-content">

                            <div class="modal-header">

                                <h5 class="modal-title">
                                    Confirm Examination Booking
                                </h5>

                                <button
                                    type="button"
                                    class="btn-close"
                                    aria-label="Close"
                                    :disabled="bookingInProgress"
                                    @click="closeBookingModal"
                                ></button>

                            </div>

                            <div class="modal-body">

                                <div
                                    v-if="bookingError"
                                    class="alert alert-danger"
                                >
                                    {{ bookingError }}
                                </div>

                                <p>

                                    Please verify your examination
                                    details before confirming.

                                </p>

                                <div class="bg-light rounded p-3">

                                    <h5>
                                        {{ examination.exam_name }}
                                    </h5>

                                    <p class="text-muted">

                                        {{ examination.course_code }}

                                        -

                                        {{ examination.course_name }}

                                    </p>

                                    <hr />

                                    <div class="row g-3">

                                        <div class="col-6">

                                            <small class="text-muted">
                                                Examination Date
                                            </small>

                                            <div class="fw-semibold">

                                                {{ formatDate(
                                                    selectedSlot.slot_date
                                                ) }}

                                            </div>

                                        </div>

                                        <div class="col-6">

                                            <small class="text-muted">
                                                Time (IST)
                                            </small>

                                            <div class="fw-semibold">

                                                {{ formatTime(
                                                    selectedSlot.slot_time
                                                ) }}

                                                -

                                                {{ formatTime(
                                                    selectedSlot.end_time
                                                ) }}

                                            </div>

                                        </div>

                                        <div class="col-6">

                                            <small class="text-muted">
                                                Examiner
                                            </small>

                                            <div>
                                                {{ selectedSlot.examiner_name }}
                                            </div>

                                        </div>

                                        <div class="col-6">

                                            <small class="text-muted">
                                                Duration
                                            </small>

                                            <div>

                                                {{ selectedSlot.duration ||
                                                   examination.duration }}

                                                minutes

                                            </div>

                                        </div>

                                        <div class="col-6">

                                            <small class="text-muted">
                                                Slot ID
                                            </small>

                                            <div>
                                                #{{ selectedSlot.id }}
                                            </div>

                                        </div>

                                        <div class="col-6">

                                            <small class="text-muted">
                                                Remaining Seats
                                            </small>

                                            <div class="fw-semibold text-success">

                                                {{ selectedSlot.available_seats }}

                                            </div>

                                        </div>

                                    </div>

                                </div>

                                <div class="alert alert-info small mt-3 mb-0">

                                    Only one active booking is permitted
                                    per examination.

                                    Your seat will be reserved only after
                                    successful booking confirmation.

                                </div>

                            </div>

                            <div class="modal-footer">

                                <button
                                    class="btn btn-secondary"
                                    :disabled="bookingInProgress"
                                    @click="closeBookingModal"
                                >
                                    Go Back
                                </button>

                                <button
                                    class="btn btn-gradex"
                                    :disabled="
                                        bookingInProgress ||
                                        !selectedSlot?.can_book
                                    "
                                    @click="confirmBooking"
                                >

                                    {{ bookingInProgress
                                        ? 'Booking...'
                                        : 'Confirm Booking' }}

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

    name: 'StudentExamDetails',

    components: {

        Navbar,

        Sidebar

    },

    data() {

        return {

            // Examination Information

            examination: null,

            course: null,

            examiner: null,

            instructions: '',

            existingBooking: null,


            // Rubric Information

            rubric: [],

            totalRubricQuestions: 0,

            totalRubricMarks: 0,

            totalRubricWeightage: 0,

            rubricComplete: false,


            // Slot Information

            slots: [],

            slotSummary: {},

            availableDates: [],

            dateFilter: '',

            statusFilter: '',


            // Loading and Error States

            loading: false,

            loadFailed: false,

            errorMessage: '',

            slotsLoading: false,

            slotsLoadFailed: false,

            slotsError: '',

            pageRequestId: 0,

            slotsRequestId: 0,

            componentActive: true,


            // Booking Confirmation

            showBookingModal: false,

            selectedSlot: null,

            bookingInProgress: false,

            bookingError: ''

        }

    },

    computed: {

        // Retrieve Examination ID from URL

        examId() {

            return Number(

                this.$route.params.examId ??

                this.$route.params.exam_id ??

                this.$route.params.id

            )

        },


        // Existing Booking ID

        existingBookingId() {

            return (

                this.existingBooking?.id ||

                this.existingBooking?.booking_id ||

                this.examination?.existing_booking_id ||

                null

            )

        },


        // Slot Statistics

        slotStatistics() {

            return [

                {

                    title: 'Total Slots',

                    value: this.slotSummary.total_slots ?? 0,

                    color: 'text-dark'

                },

                {

                    title: 'Available Slots',

                    value: this.slotSummary.available_slots ?? 0,

                    color: 'text-success'

                },

                {

                    title: 'Full Slots',

                    value: this.slotSummary.full_slots ?? 0,

                    color: 'text-danger'

                },

                {

                    title: 'Available Seats',

                    value:

                        this.slotSummary.available_seats ??

                        this.slotSummary.total_available_seats ??

                        this.examination?.available_seats ??

                        0,

                    color: 'text-primary'

                }

            ]

        }

    },

    mounted() {

        this.loadPage()

    },

    watch: {

        examId() {

            this.showBookingModal = false

            this.selectedSlot = null

            this.bookingError = ''

            this.dateFilter = ''

            this.statusFilter = ''

            this.loadPage()

        }

    },

    beforeUnmount() {

        this.componentActive = false

        this.pageRequestId++

        this.slotsRequestId++

    },

    methods: {

        // ==================================================
        // Load Examination Page
        // ==================================================

        async loadPage() {

            const requestId = ++this.pageRequestId

            this.slotsRequestId++

            this.loading = true

            this.loadFailed = false

            this.errorMessage = ''

            this.slotsError = ''

            this.slotsLoading = false

            this.examination = null

            this.course = null

            this.examiner = null

            this.instructions = ''

            this.existingBooking = null

            this.rubric = []

            this.totalRubricQuestions = 0

            this.totalRubricMarks = 0

            this.totalRubricWeightage = 0

            this.rubricComplete = false

            this.slots = []

            this.slotSummary = {}

            this.availableDates = []

            try {

                if (

                    !Number.isInteger(this.examId) ||

                    this.examId <= 0

                ) {

                    this.loadFailed = true

                    this.errorMessage = 'Invalid examination ID.'

                    return

                }

                const response = await api.get(

                    `/student/examinations/${this.examId}`

                )

                if (requestId !== this.pageRequestId) {

                    return

                }

                const data = response.data

                this.examination = data.examination

                this.course = data.course || null

                this.examiner = data.examiner || null

                this.instructions = data.instructions || ''

                this.existingBooking = data.existing_booking || null

                this.rubric = Array.isArray(data.rubric)

                    ? data.rubric

                    : (data.rubric?.questions || [])

                this.totalRubricQuestions =

                    data.total_rubric_questions ??

                    this.rubric.length

                this.totalRubricMarks =

                    data.total_rubric_marks ?? 0

                this.totalRubricWeightage =

                    data.total_rubric_weightage ?? 0

                this.rubricComplete = Boolean(

                    data.rubric_complete

                )

                await this.loadSlots()

            }

            catch (error) {

                if (requestId !== this.pageRequestId) {

                    return

                }

                this.loadFailed = true

                if (!this.handleAuthError(error)) {

                    this.errorMessage =

                        error.response?.data?.message ||

                        'Unable to load examination details.'

                }

            }

            finally {

                if (requestId === this.pageRequestId) {

                    this.loading = false

                }

            }

        },


        // ==================================================
        // Retrieve Examination Slots
        // ==================================================

        async loadSlots() {

            const requestId = ++this.slotsRequestId

            this.slotsLoading = true

            this.slotsLoadFailed = false

            this.slotsError = ''

            const params = {}

            if (this.dateFilter) {

                params.date = this.dateFilter

            }

            if (this.statusFilter) {

                params.status = this.statusFilter

            }

            try {

                const response = await api.get(

                    `/student/examinations/${this.examId}/slots`,

                    { params }

                )

                if (requestId !== this.slotsRequestId) {

                    return

                }

                const data = response.data

                this.slots = Array.isArray(data.slots)

                    ? data.slots

                    : []

                this.slotSummary = data

                this.availableDates = data.available_dates || []

                // Update booking information if returned
                // by the slots API

                if (this.examination) {

                    const fields = [

                        'can_book',

                        'booking_status',

                        'booking_message',

                        'available_slots',

                        'available_seats',

                        'existing_booking_id',

                        'existing_booking_status'

                    ]

                    for (const field of fields) {

                        if (data[field] !== undefined) {

                            this.examination[field] = data[field]

                        }

                    }

                }

                if (data.existing_booking !== undefined) {

                    this.existingBooking = data.existing_booking

                }

            }

            catch (error) {

                if (requestId !== this.slotsRequestId) {

                    return

                }

                this.slots = []

                this.slotSummary = {}

                this.slotsLoadFailed = true

                if (!this.handleAuthError(error)) {

                    this.slotsError =

                        error.response?.data?.message ||

                        'Unable to retrieve examination slots.'

                }

            }

            finally {

                if (requestId === this.slotsRequestId) {

                    this.slotsLoading = false

                }

            }

        },


        // ==================================================
        // Reset Slot Filters
        // ==================================================

        async resetFilters() {

            if (this.slotsLoading || this.bookingInProgress) {

                return

            }

            this.dateFilter = ''

            this.statusFilter = ''

            await this.loadSlots()

        },


        // ==================================================
        // Check Whether Slot Is Already Booked
        // ==================================================

        isMyBookedSlot(slot) {

            const existingSlotId = this.existingBooking?.slot_id

            const bookingStatus =

                this.existingBooking?.booking_status ||

                this.existingBooking?.status ||

                this.examination?.existing_booking_status

            if (

                existingSlotId != null &&

                Number(existingSlotId) === Number(slot.id) &&

                ['Booked', 'Completed'].includes(bookingStatus)

            ) {

                return true

            }

            return Boolean(

                slot.is_booked_by_student ||

                slot.is_my_booking ||

                slot.is_booked_by_me

            )

        },


        // ==================================================
        // Select Examination Slot
        // ==================================================

        selectSlot(slot) {

            if (

                !slot.can_book ||

                this.slotsLoading ||

                this.bookingInProgress

            ) {

                return

            }

            this.selectedSlot = slot

            this.bookingError = ''

            this.showBookingModal = true

        },


        // ==================================================
        // Close Booking Confirmation
        // ==================================================

        closeBookingModal() {

            if (this.bookingInProgress) {

                return

            }

            this.showBookingModal = false

            this.selectedSlot = null

            this.bookingError = ''

        },


        // ==================================================
        // Confirm Examination Booking
        // ==================================================

        async confirmBooking() {

            if (

                !this.selectedSlot ||

                !this.selectedSlot.can_book ||

                this.bookingInProgress

            ) {

                return

            }

            this.bookingInProgress = true

            this.bookingError = ''

            const slotId = Number(this.selectedSlot.id)

            const examId = this.examId

            let booking

            try {

                const response = await api.post(

                    '/student/bookings',

                    {

                        slot_id: slotId

                    }

                )

                booking = response.data.booking

            }

            catch (error) {

                if (

                    !this.componentActive ||

                    this.examId !== examId

                ) {

                    return

                }

                if (!this.handleAuthError(error)) {

                    this.bookingError =

                        error.response?.data?.message ||

                        'Unable to confirm booking. Refresh your bookings before retrying.'

                    // Refresh slots when availability or
                    // examination eligibility has changed

                    if (

                        error.response?.status === 409 ||

                        error.response?.status === 404

                    ) {

                        await this.loadSlots()

                        if (

                            this.componentActive &&

                            this.examId === examId &&

                            this.selectedSlot

                        ) {

                            const updatedSlot = this.slots.find(

                                slot => Number(slot.id) === slotId

                            )

                            this.selectedSlot = updatedSlot || {

                                ...this.selectedSlot,

                                can_book: false

                            }

                        }

                    }

                }

                return

            }

            finally {

                this.bookingInProgress = false

            }

            // Avoid navigating if the student has
            // already left the examination page

            if (

                !this.componentActive ||

                this.examId !== examId

            ) {

                return

            }

            this.showBookingModal = false

            this.selectedSlot = null

            // Booking is already saved by the backend

            if (!booking?.id) {

                this.errorMessage =

                    'Booking request succeeded. Please check My Bookings.'

                await this.loadPage()

                return

            }

            await this.viewMyBooking(booking.id)

        },


        // ==================================================
        // Navigate to My Bookings
        // ==================================================

        async viewMyBooking(bookingId) {

            const destination = {

                path: '/student/bookings'

            }

            if (bookingId) {

                destination.query = {

                    booking_id: bookingId

                }

            }

            try {

                await this.$router.push(destination)

            }

            catch {

                this.errorMessage =

                    'Unable to open My Bookings. Please use the sidebar.'

            }

        },


        // ==================================================
        // Calculate Occupied Seats
        // ==================================================

        occupiedSeats(slot) {

            const capacity = Number(slot.capacity) || 0

            const availableSeats =

                Number(slot.available_seats) || 0

            return Math.min(

                capacity,

                Math.max(0, capacity - availableSeats)

            )

        },


        // ==================================================
        // Calculate Seat Occupancy Percentage
        // ==================================================

        occupancyPercentage(slot) {

            const capacity = Number(slot.capacity) || 0

            if (capacity <= 0) {

                return 0

            }

            return Math.min(

                100,

                Math.max(

                    0,

                    Math.round(

                        this.occupiedSeats(slot) /

                        capacity * 100

                    )

                )

            )

        },


        // ==================================================
        // Status Badge Classes
        // ==================================================

        statusClass(status) {

            const classes = {

                'Active': 'bg-success',

                'Available': 'bg-success',

                'Full': 'bg-danger',

                'Booking Open': 'bg-success',

                'Not Yet Open': 'bg-warning text-dark',

                'Booking Closed': 'bg-secondary',

                'Already Booked': 'bg-primary',

                'Booked': 'bg-primary',

                'Completed': 'bg-success',

                'Cancelled': 'bg-danger',

                'No Available Slots': 'bg-danger',

                'Unavailable': 'bg-secondary',

                'Expired': 'bg-secondary',

                'Closed': 'bg-secondary',

                'Upcoming': 'bg-primary'

            }

            return classes[status] || 'bg-secondary'

        },


        // ==================================================
        // Format Date
        // ==================================================

        formatDate(value) {

            if (!value) {

                return '-'

            }

            const datePart = String(value).split('T')[0]

            const parts = datePart.split('-')

            if (parts.length !== 3) {

                return datePart

            }

            const [year, month, day] = parts

            return `${day}/${month}/${year}`

        },


        // ==================================================
        // Format Time
        // ==================================================

        formatTime(value) {

            return value

                ? String(value).substring(0, 5)

                : '-'

        },


        // ==================================================
        // Format Examination Date and Time (IST)
        // ==================================================

        formatDateTime(value) {

            if (!value) {

                return '-'

            }

            const [datePart, timePart] =

                String(value).replace(' ', 'T').split('T')

            return (

                this.formatDate(datePart) +

                ' ' +

                this.formatTime(timePart)

            )

        },


        // ==================================================
        // Handle Authentication Errors
        // ==================================================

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
