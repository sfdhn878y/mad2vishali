
<template>

    <div class="min-vh-100">

        <Navbar role="Examiner" />

        <div class="d-flex flex-column flex-md-row">

            <Sidebar role="Examiner" />

            <main class="gradex-content">

                <h2 class="gradex-page-title">
                    Examination History
                </h2>

                <p class="text-muted mb-4">
                    Review past examinations and student performance.
                </p>

                <!-- Error Message -->

                <div
                    v-if="errorMessage"
                    class="alert alert-danger"
                >
                    {{ errorMessage }}
                </div>

                <!-- Historical Statistics -->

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

                <!-- Student Performance Overview -->

                <div class="card gradex-card p-4 mb-4">

                    <h5 class="mb-3">
                        Student Performance Overview
                    </h5>

                    <p class="text-muted small">
                        Performance statistics across all evaluated
                        student bookings.
                    </p>

                    <div class="row g-3">

                        <div
                            v-for="metric in performanceMetrics"
                            :key="metric.title"
                            class="col-md-4"
                        >

                            <div class="border rounded p-3 h-100">

                                <small class="text-muted">
                                    {{ metric.title }}
                                </small>

                                <h3
                                    class="mt-2"
                                    :class="metric.color"
                                >
                                    {{ formatPercentage(metric.value) }}
                                </h3>

                                <div
                                    v-if="metric.value !== null
                                        && !loading
                                        && !loadFailed"
                                    class="progress"
                                    style="height: 8px"
                                >

                                    <div
                                        class="progress-bar"
                                        :class="metric.barColor"
                                        :style="{
                                            width: metric.value + '%'
                                        }"
                                    ></div>

                                </div>

                            </div>

                        </div>

                    </div>

                </div>

                <!-- Additional Statistics -->

                <div class="card gradex-card p-4 mb-4">

                    <h5 class="mb-3">
                        Evaluation and Publication Summary
                    </h5>

                    <div class="row g-3">

                        <div
                            v-for="item in additionalStatistics"
                            :key="item.title"
                            class="col-sm-6 col-lg-3"
                        >

                            <div class="border rounded p-3">

                                <small class="text-muted">
                                    {{ item.title }}
                                </small>

                                <h4
                                    class="mt-2 mb-0"
                                    :class="item.color"
                                >
                                    {{ loading || loadFailed
                                        ? '—'
                                        : item.value }}
                                </h4>

                            </div>

                        </div>

                    </div>

                </div>

                <!-- Search and Filters -->

                <div class="card gradex-card p-4 mb-4">

                    <div class="row g-3">

                        <div class="col-12">

                            <label class="form-label">
                                Search Historical Records
                            </label>

                            <input
                                type="text"
                                class="form-control"
                                v-model="search"
                                placeholder="Search student, email, ID or examination..."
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

                                <option value="Evaluated">
                                    Evaluated
                                </option>

                                <option value="Pending">
                                    Pending
                                </option>

                                <option value="Not Applicable">
                                    Not Applicable
                                </option>

                            </select>

                        </div>

                        <!-- Publication Filter -->

                        <div class="col-md-6">

                            <label class="form-label">
                                Publication Status
                            </label>

                            <select
                                class="form-select"
                                v-model="publicationFilter"
                            >

                                <option value="All">
                                    All Publication Status
                                </option>

                                <option value="Published">
                                    Published
                                </option>

                                <option value="Not Published">
                                    Not Published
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
                                @click="loadHistory"
                                :disabled="loading || loadingDetails"
                            >
                                Refresh
                            </button>

                        </div>

                    </div>

                </div>

                <!-- Individual Historical Record -->

                <div
                    v-if="selectedRecord"
                    class="card gradex-card p-4 mb-4"
                >

                    <div class="d-flex justify-content-between
                                align-items-center mb-3">

                        <h5 class="mb-0">
                            Historical Record Details
                        </h5>

                        <button
                            class="btn btn-outline-secondary btn-sm"
                            @click="selectedRecord = null"
                        >
                            Close
                        </button>

                    </div>

                    <div class="alert alert-info">
                        This is a read-only historical record.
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
                                {{ selectedRecord.booking.student_id }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Student Name
                            </small>

                            <p class="fw-semibold">
                                {{ selectedRecord.booking.student_name }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Email
                            </small>

                            <p>
                                {{ selectedRecord.booking.student_email }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Phone Number
                            </small>

                            <p>
                                {{ selectedRecord.booking.student_phone || '-' }}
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
                                {{ selectedRecord.booking.exam_name }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Course
                            </small>

                            <p>
                                {{ selectedRecord.booking.course_code }}
                                -
                                {{ selectedRecord.booking.course_name }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Examination Type
                            </small>

                            <p>
                                {{ selectedRecord.booking.exam_type }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Examination Date
                            </small>

                            <p>
                                {{ formatDate(
                                    selectedRecord.booking.slot_date
                                ) }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Examination Time (IST)
                            </small>

                            <p>

                                {{ formatTime(
                                    selectedRecord.booking.slot_time
                                ) }}

                                -

                                {{ formatTime(
                                    selectedRecord.booking.end_time
                                ) }}

                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Assigned Examiner
                            </small>

                            <p>
                                {{ selectedRecord.booking.examiner_name }}
                            </p>

                        </div>

                    </div>

                    <hr>

                    <!-- Booking Information -->

                    <h6 class="text-primary mb-3">
                        Booking Information
                    </h6>

                    <div class="row g-3">

                        <div class="col-md-6">

                            <small class="text-muted">
                                Booking ID
                            </small>

                            <p>
                                {{ selectedRecord.booking.id }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Booked On (IST)
                            </small>

                            <p>
                                {{ formatTimestamp(
                                    selectedRecord.booking.booking_date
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
                                        selectedRecord.booking.booking_status
                                    )"
                                >
                                    {{ selectedRecord.booking.booking_status }}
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
                                        selectedRecord.booking.evaluation_status
                                    )"
                                >
                                    {{ selectedRecord.booking.evaluation_status }}
                                </span>

                            </p>

                        </div>

                    </div>

                    <!-- Cancelled Booking Information -->

                    <div
                        v-if="selectedRecord.booking.booking_status
                            === 'Cancelled'"
                        class="alert alert-warning"
                    >
                        This booking was cancelled.
                        Evaluation and results are not applicable.
                    </div>

                    <!-- Pending Evaluation Information -->

                    <div
                        v-else-if="selectedRecord.booking.evaluation_status
                            === 'Pending'"
                        class="alert alert-warning"
                    >
                        This examination has been completed,
                        but evaluation is still pending.
                    </div>

                    <!-- Submitted Evaluation Details -->

                    <div
                        v-if="selectedRecord.booking.evaluation_status
                            === 'Evaluated'
                            && selectedRecord.evaluation_details?.evaluation"
                    >

                        <hr>

                        <h6 class="text-primary mb-3">
                            Evaluation Summary
                        </h6>

                        <div class="row g-3 mb-4">

                            <div class="col-md-4">

                                <div class="border rounded p-3">

                                    <small class="text-muted">
                                        Total Marks
                                    </small>

                                    <h4 class="text-success mt-2 mb-0">

                                        {{ selectedRecord.booking.total_marks }}

                                        /

                                        {{ selectedRecord.booking.max_marks }}

                                    </h4>

                                </div>

                            </div>

                            <div class="col-md-4">

                                <div class="border rounded p-3">

                                    <small class="text-muted">
                                        Percentage
                                    </small>

                                    <h4 class="text-primary mt-2 mb-0">

                                        {{ formatPercentage(
                                            selectedRecord.booking.percentage
                                        ) }}

                                    </h4>

                                </div>

                            </div>

                            <div class="col-md-4">

                                <div class="border rounded p-3">

                                    <small class="text-muted">
                                        Result Status
                                    </small>

                                    <h6
                                        class="mt-2 mb-0"
                                        :class="selectedRecord.booking.results_published
                                            ? 'text-success'
                                            : 'text-warning'"
                                    >

                                        {{ publicationStatus(
                                            selectedRecord.booking
                                        ) }}

                                    </h6>

                                </div>

                            </div>

                        </div>

                        <!-- Individual Rubric Marks -->

                        <h5 class="mb-3">
                            Rubric-wise Marks
                        </h5>

                        <div class="table-responsive">

                            <table class="table gradex-table align-middle">

                                <thead>

                                    <tr>

                                        <th>S.No.</th>

                                        <th>Question</th>

                                        <th>Maximum Marks</th>

                                        <th>Weightage</th>

                                        <th>Awarded Marks</th>

                                    </tr>

                                </thead>

                                <tbody>

                                    <tr
                                        v-for="(question, index)
                                            in selectedRecord.evaluation_details.questions"
                                        :key="question.question_id"
                                    >

                                        <td>
                                            {{ index + 1 }}
                                        </td>

                                        <td>

                                            <div class="fw-semibold">
                                                {{ question.question }}
                                            </div>

                                            <small class="text-muted">
                                                {{ question.description }}
                                            </small>

                                        </td>

                                        <td>
                                            {{ question.max_marks }}
                                        </td>

                                        <td>
                                            {{ question.weightage }}%
                                        </td>

                                        <td class="fw-semibold text-success">
                                            {{ question.awarded_marks ?? '-' }}
                                        </td>

                                    </tr>

                                </tbody>

                                <tfoot>

                                    <tr class="fw-semibold">

                                        <td colspan="2">
                                            Total
                                        </td>

                                        <td>
                                            {{ selectedRecord.booking.max_marks }}
                                        </td>

                                        <td>100%</td>

                                        <td>
                                            {{ selectedRecord.booking.total_marks }}
                                        </td>

                                    </tr>

                                </tfoot>

                            </table>

                        </div>

                        <!-- Examiner Remarks -->

                        <div class="border rounded p-3 mb-3">

                            <h6>
                                Examiner Remarks
                            </h6>

                            <p
                                class="mb-0"
                                style="white-space: pre-wrap"
                            >
                                {{ selectedRecord.booking.remarks
                                    || 'No remarks provided.' }}
                            </p>

                        </div>

                        <!-- Evaluation Metadata -->

                        <div class="row g-3">

                            <div class="col-md-6">

                                <small class="text-muted">
                                    Evaluated By
                                </small>

                                <p>
                                    {{ selectedRecord.evaluation_details
                                        .evaluation.examiner_name }}
                                </p>

                            </div>

                            <div class="col-md-6">

                                <small class="text-muted">
                                    Last Evaluated On (IST)
                                </small>

                                <p>
                                    {{ formatTimestamp(
                                        selectedRecord.booking.evaluation_date
                                    ) }}
                                </p>

                            </div>

                        </div>

                    </div>

                </div>

                <!-- Loading State -->

                <div
                    v-if="loading || loadingDetails"
                    class="alert alert-info"
                >
                    Loading examination history...
                </div>

                <!-- Loading Failure -->

                <div
                    v-if="loadFailed && !loading"
                    class="card gradex-card p-4 text-center"
                >

                    <p class="text-muted">
                        Unable to retrieve examination history.
                    </p>

                    <button
                        class="btn btn-gradex"
                        @click="loadHistory"
                    >
                        Retry
                    </button>

                </div>

                <!-- Historical Records Table -->

                <div
                    v-if="!loading && !loadFailed"
                    class="card gradex-card p-4"
                >

                    <div class="d-flex justify-content-between
                                align-items-center mb-3">

                        <h5 class="mb-0">
                            Historical Records
                        </h5>

                        <small class="text-muted">

                            Showing {{ filteredHistory.length }}
                            of {{ history.length }} records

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

                                    <th>Date</th>

                                    <th>Booking Status</th>

                                    <th>Evaluation</th>

                                    <th>Marks</th>

                                    <th>Percentage</th>

                                    <th>Results</th>

                                    <th>Actions</th>

                                </tr>

                            </thead>

                            <tbody>

                                <tr
                                    v-for="(record, index)
                                        in filteredHistory"
                                    :key="record.id"
                                >

                                    <td>
                                        {{ index + 1 }}
                                    </td>

                                    <td>

                                        <div class="fw-semibold">
                                            {{ record.student_name }}
                                        </div>

                                        <small class="text-muted">
                                            {{ record.student_email }}
                                        </small>

                                    </td>

                                    <td>

                                        <div>
                                            {{ record.exam_name }}
                                        </div>

                                        <small class="text-muted">
                                            {{ record.course_code }}
                                        </small>

                                    </td>

                                    <td>
                                        {{ formatDate(record.slot_date) }}
                                    </td>

                                    <td>

                                        <span
                                            class="badge"
                                            :class="bookingStatusClass(
                                                record.booking_status
                                            )"
                                        >
                                            {{ record.booking_status }}
                                        </span>

                                    </td>

                                    <td>

                                        <span
                                            class="badge"
                                            :class="evaluationStatusClass(
                                                record.evaluation_status
                                            )"
                                        >
                                            {{ record.evaluation_status }}
                                        </span>

                                    </td>

                                    <td>

                                        {{ record.evaluation_status === 'Evaluated'
                                            && record.total_marks !== null

                                            ? `${record.total_marks} / ${record.max_marks}`

                                            : '-' }}

                                    </td>

                                    <td>
                                        {{ formatPercentage(
                                            record.percentage
                                        ) }}
                                    </td>

                                    <td>

                                        <span
                                            :class="publicationStatus(record)
                                                === 'Published'
                                                ? 'text-success'
                                                : 'text-muted'"
                                        >
                                            {{ publicationStatus(record) }}
                                        </span>

                                    </td>

                                    <td>

                                        <button
                                            class="btn btn-outline-primary btn-sm"
                                            @click="viewRecord(record.id)"
                                            :disabled="loadingDetails"
                                        >
                                            View
                                        </button>

                                    </td>

                                </tr>

                                <!-- Empty State -->

                                <tr v-if="filteredHistory.length === 0">

                                    <td
                                        colspan="10"
                                        class="text-center text-muted py-5"
                                    >

                                        <h6>

                                            {{ history.length === 0

                                                ? 'No examination history available'

                                                : 'No matching historical records' }}

                                        </h6>

                                        <p class="mb-0">

                                            {{ history.length === 0

                                                ? 'Completed and cancelled bookings will appear here.'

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

    name: 'ExaminerHistory',

    components: {
        Navbar,
        Sidebar
    },

    data() {

        return {

            history: [],

            statistics: {

                total_records: 0,

                completed_bookings: 0,

                cancelled_bookings: 0,

                evaluated_bookings: 0,

                pending_evaluations: 0,

                published_results: 0,

                unpublished_results: 0,

                conducted_examinations: 0,

                unique_completed_students: 0,

                average_percentage: null,

                highest_percentage: null,

                lowest_percentage: null

            },

            selectedRecord: null,

            search: '',

            examFilter: 'All',

            bookingFilter: 'All',

            evaluationFilter: 'All',

            publicationFilter: 'All',

            loading: false,

            loadingDetails: false,

            loadFailed: false,

            errorMessage: ''

        }

    },

    computed: {

        // Main Historical Statistics

        statisticsCards() {

            return [

                {
                    title: 'Conducted Examinations',
                    value: this.statistics.conducted_examinations,
                    color: 'text-primary'
                },

                {
                    title: 'Completed Bookings',
                    value: this.statistics.completed_bookings,
                    color: 'text-success'
                },

                {
                    title: 'Evaluated Bookings',
                    value: this.statistics.evaluated_bookings,
                    color: 'text-success'
                },

                {
                    title: 'Cancelled Bookings',
                    value: this.statistics.cancelled_bookings,
                    color: 'text-danger'
                }

            ]

        },


        // Performance Statistics

        performanceMetrics() {

            return [

                {
                    title: 'Average Percentage',
                    value: this.statistics.average_percentage,
                    color: 'text-primary',
                    barColor: 'bg-primary'
                },

                {
                    title: 'Highest Percentage',
                    value: this.statistics.highest_percentage,
                    color: 'text-success',
                    barColor: 'bg-success'
                },

                {
                    title: 'Lowest Percentage',
                    value: this.statistics.lowest_percentage,
                    color: 'text-secondary',
                    barColor: 'bg-secondary'
                }

            ]

        },


        // Additional Statistics

        additionalStatistics() {

            return [

                {
                    title: 'Unique Completed Students',
                    value: this.statistics.unique_completed_students,
                    color: 'text-primary'
                },

                {
                    title: 'Pending Evaluations',
                    value: this.statistics.pending_evaluations,
                    color: 'text-warning'
                },

                {
                    title: 'Published Results',
                    value: this.statistics.published_results,
                    color: 'text-success'
                },

                {
                    title: 'Unpublished Evaluations',
                    value: this.statistics.unpublished_results,
                    color: 'text-secondary'
                }

            ]

        },


        // Unique Examination Options

        examinationOptions() {

            const examinations = new Map()

            this.history.forEach(record => {

                if (record.exam_id !== null) {

                    examinations.set(

                        record.exam_id,

                        {
                            id: record.exam_id,
                            name: record.exam_name
                        }

                    )

                }

            })

            return Array.from(examinations.values())

        },


        // Search and Filter History

        filteredHistory() {

            const keyword = this.search.trim().toLowerCase()

            return this.history.filter(record => {

                const matchesSearch =

                    (record.student_name || '')
                        .toLowerCase().includes(keyword) ||

                    (record.student_email || '')
                        .toLowerCase().includes(keyword) ||

                    (record.exam_name || '')
                        .toLowerCase().includes(keyword) ||

                    (record.course_code || '')
                        .toLowerCase().includes(keyword) ||

                    String(record.student_id)
                        .includes(keyword)

                const matchesExam =

                    this.examFilter === 'All' ||

                    record.exam_id === this.examFilter

                const matchesBookingStatus =

                    this.bookingFilter === 'All' ||

                    record.booking_status === this.bookingFilter

                const matchesEvaluationStatus =

                    this.evaluationFilter === 'All' ||

                    record.evaluation_status === this.evaluationFilter

                const matchesPublication =

                    this.publicationFilter === 'All' ||

                    this.publicationStatus(record) ===
                        this.publicationFilter

                return (

                    matchesSearch &&

                    matchesExam &&

                    matchesBookingStatus &&

                    matchesEvaluationStatus &&

                    matchesPublication

                )

            })

        }

    },

    mounted() {

        this.loadHistory()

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


        // Retrieve History and Statistics

        async loadHistory() {

            if (this.loading || this.loadingDetails) {

                return

            }

            this.loading = true

            this.loadFailed = false

            this.errorMessage = ''

            this.selectedRecord = null

            try {

                const [historyResponse, statisticsResponse] =

                    await Promise.all([

                        api.get('/examiner/history'),

                        api.get('/examiner/history/statistics')

                    ])

                this.history = historyResponse.data

                this.statistics = statisticsResponse.data

                if (

                    this.examFilter !== 'All' &&

                    !this.examinationOptions.some(

                        exam => exam.id === this.examFilter

                    )

                ) {

                    this.examFilter = 'All'

                }

            }

            catch (error) {

                this.loadFailed = true

                this.history = []

                this.handleError(

                    error,

                    'Unable to retrieve examination history.'

                )

            }

            finally {

                this.loading = false

            }

        },


        // Retrieve Individual Historical Record

        async viewRecord(bookingId) {

            if (this.loadingDetails || this.loading) {

                return

            }

            this.loadingDetails = true

            this.errorMessage = ''

            this.selectedRecord = null

            try {

                const response = await api.get(

                    `/examiner/history/${bookingId}`

                )

                this.selectedRecord = response.data

                window.scrollTo({

                    top: 0,

                    behavior: 'smooth'

                })

            }

            catch (error) {

                this.handleError(

                    error,

                    'Unable to retrieve historical record.'

                )

            }

            finally {

                this.loadingDetails = false

            }

        },


        // Reset Filters

        resetFilters() {

            this.search = ''

            this.examFilter = 'All'

            this.bookingFilter = 'All'

            this.evaluationFilter = 'All'

            this.publicationFilter = 'All'

        },


        // Determine Individual Result Status

        publicationStatus(record) {

            if (record.evaluation_status !== 'Evaluated') {

                return 'Not Applicable'

            }

            return record.results_published

                ? 'Published'

                : 'Not Published'

        },


        // Booking Status Colour

        bookingStatusClass(status) {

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


        // Format Percentage

        formatPercentage(value) {

            if (
                value === null ||
                value === undefined ||
                this.loading ||
                this.loadFailed
            ) {

                return '—'

            }

            const percentage = Number(value)

            if (!Number.isFinite(percentage)) {

                return '—'

            }

            return `${percentage.toFixed(2)}%`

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


        // Convert UTC Timestamp to IST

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
