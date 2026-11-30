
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
                            My Results
                        </h2>

                        <p class="text-muted mb-0">
                            View your examination results and academic performance.
                        </p>

                    </div>

                    <button
                        class="btn btn-outline-primary"
                        :disabled="loading || resultsLoading"
                        @click="loadPage"
                    >
                        Refresh Results
                    </button>

                </div>

                <!-- Error Message -->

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
                    Loading examination results...
                </div>

                <!-- Failed Request -->

                <div
                    v-else-if="loadFailed"
                    class="card gradex-card p-5 text-center"
                >

                    <h5>Unable to Load Results</h5>

                    <p class="text-muted">
                        Please try again.
                    </p>

                    <button
                        class="btn btn-gradex align-self-center"
                        @click="loadPage"
                    >
                        Retry
                    </button>

                </div>

                <div v-else>

                    <!-- Performance Statistics -->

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
                                    {{ stat.value }}
                                </h3>

                            </div>

                        </div>

                    </div>

                    <!-- Overall Performance -->

                    <div class="card gradex-card p-4 mb-4">

                        <h5 class="mb-3">
                            Overall Performance
                        </h5>

                        <div class="row g-4">

                            <div class="col-md-4">

                                <small class="text-muted">
                                    Total Marks Obtained
                                </small>

                                <h3 class="mt-1">

                                    {{ statistics.total_marks_obtained ?? 0 }}

                                    /

                                    {{ statistics.total_max_marks ?? 0 }}

                                </h3>

                            </div>

                            <div class="col-md-4">

                                <small class="text-muted">
                                    Overall Percentage
                                </small>

                                <h3 class="text-primary mt-1">

                                    {{ formatPercentage(
                                        statistics.overall_percentage
                                    ) }}

                                </h3>

                            </div>

                            <div class="col-md-4">

                                <small class="text-muted">
                                    Courses Evaluated
                                </small>

                                <h3 class="mt-1">

                                    {{ statistics.total_courses ?? 0 }}

                                </h3>

                            </div>

                        </div>

                        <div
                            v-if="statistics.overall_percentage != null"
                            class="progress mt-3"
                            style="height: 12px;"
                        >

                            <div
                                class="progress-bar bg-success"
                                :style="{
                                    width: progressWidth(
                                        statistics.overall_percentage
                                    )
                                }"
                            ></div>

                        </div>

                        <p class="text-muted small mt-3 mb-0">

                            Performance statistics are calculated
                            using published results only.

                        </p>

                    </div>

                    <!-- Search and Filters -->

                    <div class="card gradex-card p-4 mb-4">

                        <h5 class="mb-3">
                            Search and Filter Published Results
                        </h5>

                        <form @submit.prevent="loadResults">

                            <div class="row g-3">

                                <div class="col-12">

                                    <label class="form-label">
                                        Search Results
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
                                            v-for="course in courses"
                                            :key="course.id"
                                            :value="course.id"
                                        >

                                            {{ course.course_code }}

                                            -

                                            {{ course.course_name }}

                                        </option>

                                    </select>

                                </div>

                                <div class="col-md-6">

                                    <label class="form-label">
                                        Examination Type
                                    </label>

                                    <select
                                        class="form-select"
                                        v-model="examTypeFilter"
                                    >

                                        <option value="">
                                            All Examination Types
                                        </option>

                                        <option
                                            v-for="type in examTypes"
                                            :key="type"
                                            :value="type"
                                        >
                                            {{ type }}
                                        </option>

                                    </select>

                                </div>

                                <div class="col-12">

                                    <div class="d-flex flex-wrap gap-2">

                                        <button
                                            type="submit"
                                            class="btn btn-gradex"
                                            :disabled="resultsLoading"
                                        >
                                            Apply Filters
                                        </button>

                                        <button
                                            type="button"
                                            class="btn btn-outline-secondary"
                                            :disabled="resultsLoading"
                                            @click="resetFilters"
                                        >
                                            Reset Filters
                                        </button>

                                    </div>

                                </div>

                            </div>

                        </form>

                    </div>

                    <!-- Published Results Heading -->

                    <div class="d-flex flex-wrap justify-content-between
                                align-items-center mb-3">

                        <h5 class="mb-0">
                            Published Results
                        </h5>

                        <small class="text-muted">

                            Showing {{ results.length }} result(s)

                        </small>

                    </div>

                    <!-- Results Loading -->

                    <div
                        v-if="resultsLoading"
                        class="alert alert-info"
                    >
                        Loading published results...
                    </div>

                    <div
                        v-else-if="resultsError"
                        class="alert alert-danger"
                    >

                        {{ resultsError }}

                        <button
                            class="btn btn-outline-danger btn-sm ms-2"
                            @click="loadResults"
                        >
                            Retry
                        </button>

                    </div>

                    <!-- Empty Results -->

                    <div
                        v-else-if="results.length === 0"
                        class="card gradex-card p-5 text-center mb-4"
                    >

                        <h5>No Published Results Found</h5>

                        <p class="text-muted mb-3">

                            Your results will appear here after
                            the administrator publishes them,
                            or no results match your filters.

                        </p>

                        <button
                            class="btn btn-outline-secondary align-self-center"
                            @click="resetFilters"
                        >
                            Clear Filters
                        </button>

                    </div>

                    <!-- Published Result Cards -->

                    <div
                        v-else
                        class="row g-3 mb-4"
                    >

                        <div
                            v-for="result in results"
                            :key="result.booking_id"
                            class="col-lg-6"
                        >

                            <div class="card gradex-card p-4 h-100">

                                <div class="d-flex flex-wrap
                                            justify-content-between
                                            align-items-start gap-2">

                                    <div>

                                        <small class="text-muted">

                                            Booking #{{ result.booking_id }}

                                        </small>

                                        <h5 class="mt-1 mb-1">
                                            {{ result.exam_name }}
                                        </h5>

                                    </div>

                                    <span class="badge bg-success">
                                        Published
                                    </span>

                                </div>

                                <p class="text-muted small">

                                    {{ result.course_code }}

                                    -

                                    {{ result.course_name }}

                                </p>

                                <hr />

                                <!-- Marks and Percentage -->

                                <div class="row g-3 mb-3">

                                    <div class="col-6">

                                        <small class="text-muted">
                                            Marks Obtained
                                        </small>

                                        <h2 class="mt-1 mb-0">

                                            {{ result.total_marks }}

                                            /

                                            {{ result.max_marks }}

                                        </h2>

                                    </div>

                                    <div class="col-6">

                                        <small class="text-muted">
                                            Percentage
                                        </small>

                                        <h2 class="text-primary mt-1 mb-0">

                                            {{ formatPercentage(
                                                result.percentage
                                            ) }}

                                        </h2>

                                    </div>

                                </div>

                                <div
                                    class="progress mb-4"
                                    style="height: 9px;"
                                >

                                    <div
                                        class="progress-bar bg-primary"
                                        :style="{
                                            width: progressWidth(
                                                result.percentage
                                            )
                                        }"
                                    ></div>

                                </div>

                                <!-- Examination Information -->

                                <div class="row g-3 mb-3">

                                    <div class="col-6">

                                        <small class="text-muted">
                                            Examination Date
                                        </small>

                                        <div>

                                            {{ formatDate(
                                                result.exam_date
                                            ) }}

                                        </div>

                                    </div>

                                    <div class="col-6">

                                        <small class="text-muted">
                                            Examination Type
                                        </small>

                                        <div>
                                            {{ result.exam_type }}
                                        </div>

                                    </div>

                                    <div class="col-6">

                                        <small class="text-muted">
                                            Examiner
                                        </small>

                                        <div>
                                            {{ result.examiner_name }}
                                        </div>

                                    </div>

                                    <div class="col-6">

                                        <small class="text-muted">
                                            Duration
                                        </small>

                                        <div>
                                            {{ result.duration }} minutes
                                        </div>

                                    </div>

                                </div>

                                <!-- Examiner Feedback -->

                                <div class="bg-light rounded p-3 mb-3">

                                    <h6>Examiner Feedback</h6>

                                    <p
                                        class="small mb-0"
                                        style="white-space: pre-wrap;"
                                    >

                                        {{ result.remarks ||
                                           'No additional feedback provided.' }}

                                    </p>

                                </div>

                                <button
                                    class="btn btn-gradex w-100 mt-auto"
                                    @click="viewResultDetails(
                                        result.booking_id
                                    )"
                                >
                                    View Detailed Result
                                </button>

                            </div>

                        </div>

                    </div>

                    <!-- Pending Results -->

                    <div class="card gradex-card p-4 mb-4">

                        <div class="d-flex flex-wrap
                                    justify-content-between
                                    align-items-center gap-2 mb-3">

                            <h5 class="mb-0">
                                Pending Results
                            </h5>

                            <span class="badge bg-secondary">

                                {{ pendingResults.length }} pending

                            </span>

                        </div>

                        <div
                            v-if="pendingResults.length === 0"
                            class="alert alert-info mb-0"
                        >
                            No pending examination results.
                        </div>

                        <div
                            v-else
                            class="table-responsive"
                        >

                            <table class="table table-bordered
                                          gradex-table align-middle mb-0">

                                <thead>

                                    <tr>

                                        <th>Examination</th>

                                        <th>Course</th>

                                        <th>Exam Date</th>

                                        <th>Examiner</th>

                                        <th>Status</th>

                                    </tr>

                                </thead>

                                <tbody>

                                    <tr
                                        v-for="result in pendingResults"
                                        :key="result.booking_id"
                                    >

                                        <td>

                                            <div class="fw-semibold">
                                                {{ result.exam_name }}
                                            </div>

                                            <small class="text-muted">

                                                Booking #{{ result.booking_id }}

                                            </small>

                                        </td>

                                        <td>

                                            {{ result.course_code }}

                                            <div class="small text-muted">
                                                {{ result.course_name }}
                                            </div>

                                        </td>

                                        <td>

                                            {{ formatDate(
                                                result.exam_date
                                            ) }}

                                        </td>

                                        <td>
                                            {{ result.examiner_name }}
                                        </td>

                                        <td>

                                            <span
                                                class="badge"
                                                :class="pendingStatusClass(
                                                    result.evaluation_status
                                                )"
                                            >

                                                {{ result.evaluation_status }}

                                            </span>

                                            <div class="small text-muted mt-2">

                                                {{ result.message }}

                                            </div>

                                        </td>

                                    </tr>

                                </tbody>

                            </table>

                        </div>

                    </div>

                </div>

                <!-- Detailed Result Modal -->

                <div
                    v-if="showDetailsModal"
                    class="modal d-block"
                    tabindex="-1"
                    role="dialog"
                    aria-modal="true"
                    aria-label="Detailed examination result"
                    style="background: rgba(0, 0, 0, 0.5);"
                    @click.self="closeDetails"
                    @keydown.esc="closeDetails"
                >

                    <div class="modal-dialog modal-xl
                                modal-dialog-scrollable">

                        <div class="modal-content">

                            <div class="modal-header">

                                <h5 class="modal-title">
                                    Detailed Examination Result
                                </h5>

                                <button
                                    type="button"
                                    class="btn-close"
                                    aria-label="Close"
                                    @click="closeDetails"
                                ></button>

                            </div>

                            <div class="modal-body">

                                <div
                                    v-if="detailsLoading"
                                    class="alert alert-info"
                                >
                                    Loading detailed result...
                                </div>

                                <div
                                    v-else-if="detailsError"
                                    class="alert alert-warning"
                                >
                                    {{ detailsError }}
                                </div>

                                <div v-else-if="selectedResult">

                                    <!-- Result Heading -->

                                    <div class="d-flex flex-wrap
                                                justify-content-between
                                                align-items-start gap-2">

                                        <div>

                                            <h4>
                                                {{ selectedResult.exam_name }}
                                            </h4>

                                            <p class="text-muted">

                                                {{ selectedResult.course_code }}

                                                -

                                                {{ selectedResult.course_name }}

                                            </p>

                                        </div>

                                        <span class="badge bg-success">
                                            Published Result
                                        </span>

                                    </div>

                                    <!-- Score Summary -->

                                    <div class="row g-3 mb-4">

                                        <div class="col-md-4">

                                            <div class="bg-light rounded p-3">

                                                <small class="text-muted">
                                                    Marks Obtained
                                                </small>

                                                <h3 class="mb-0">

                                                    {{ selectedResult.total_marks }}

                                                    /

                                                    {{ selectedResult.max_marks }}

                                                </h3>

                                            </div>

                                        </div>

                                        <div class="col-md-4">

                                            <div class="bg-light rounded p-3">

                                                <small class="text-muted">
                                                    Percentage
                                                </small>

                                                <h3 class="text-primary mb-0">

                                                    {{ formatPercentage(
                                                        selectedResult.percentage
                                                    ) }}

                                                </h3>

                                            </div>

                                        </div>

                                        <div class="col-md-4">

                                            <div class="bg-light rounded p-3">

                                                <small class="text-muted">
                                                    Evaluated Criteria
                                                </small>

                                                <h3 class="mb-0">

                                                    {{ evaluatedQuestions }}

                                                    /

                                                    {{ totalQuestions }}

                                                </h3>

                                            </div>

                                        </div>

                                    </div>

                                    <!-- Examination Details -->

                                    <div class="row g-3 mb-4">

                                        <div
                                            v-for="field in resultDetailFields"
                                            :key="field.label"
                                            class="col-md-6"
                                        >

                                            <small class="text-muted">
                                                {{ field.label }}
                                            </small>

                                            <div class="fw-semibold">
                                                {{ field.value }}
                                            </div>

                                        </div>

                                    </div>

                                    <hr />

                                    <!-- Rubric-wise Marks -->

                                    <h5 class="mb-3">
                                        Rubric-wise Evaluation
                                    </h5>

                                    <div
                                        v-if="rubricResults.length === 0"
                                        class="alert alert-info"
                                    >
                                        No individual rubric records available.
                                    </div>

                                    <div
                                        v-else
                                        class="table-responsive"
                                    >

                                        <table class="table table-bordered
                                                      gradex-table align-middle">

                                            <thead>

                                                <tr>

                                                    <th>S.No</th>

                                                    <th>Evaluation Criteria</th>

                                                    <th>Weightage</th>

                                                    <th>Maximum Marks</th>

                                                    <th>Awarded Marks</th>

                                                    <th>Percentage</th>

                                                </tr>

                                            </thead>

                                            <tbody>

                                                <tr
                                                    v-for="(item, index) in rubricResults"
                                                    :key="item.question_id"
                                                >

                                                    <td>
                                                        {{ index + 1 }}
                                                    </td>

                                                    <td>

                                                        <div class="fw-semibold">
                                                            {{ item.question }}
                                                        </div>

                                                        <small class="text-muted">

                                                            {{ item.description || '' }}

                                                        </small>

                                                    </td>

                                                    <td>
                                                        {{ item.weightage }}%
                                                    </td>

                                                    <td>
                                                        {{ item.max_marks }}
                                                    </td>

                                                    <td class="fw-semibold">

                                                        {{ item.awarded_marks ?? '-' }}

                                                    </td>

                                                    <td style="min-width: 120px;">

                                                        {{ formatPercentage(
                                                            item.percentage
                                                        ) }}

                                                        <div
                                                            v-if="item.percentage != null"
                                                            class="progress mt-1"
                                                            style="height: 6px;"
                                                        >

                                                            <div
                                                                class="progress-bar bg-primary"
                                                                :style="{
                                                                    width: progressWidth(
                                                                        item.percentage
                                                                    )
                                                                }"
                                                            ></div>

                                                        </div>

                                                    </td>

                                                </tr>

                                            </tbody>

                                            <tfoot>

                                                <tr class="table-light fw-bold">

                                                    <td colspan="2">
                                                        Total
                                                    </td>

                                                    <td>
                                                        {{ totalRubricWeightage }}%
                                                    </td>

                                                    <td>
                                                        {{ totalRubricMaxMarks }}
                                                    </td>

                                                    <td>
                                                        {{ totalRubricAwardedMarks }}
                                                    </td>

                                                    <td>

                                                        {{ formatPercentage(
                                                            selectedResult.percentage
                                                        ) }}

                                                    </td>

                                                </tr>

                                            </tfoot>

                                        </table>

                                    </div>

                                    <p class="small text-muted">

                                        Total marks are calculated using
                                        the awarded rubric marks.
                                        Weightage is displayed for reference.

                                    </p>

                                    <!-- Examiner Remarks -->

                                    <div class="bg-light rounded p-4 mt-4">

                                        <h5>
                                            Examiner Remarks and Feedback
                                        </h5>

                                        <p
                                            class="mb-0"
                                            style="white-space: pre-wrap;"
                                        >

                                            {{ selectedResult.remarks ||
                                               'No additional remarks provided.' }}

                                        </p>

                                    </div>

                                    <div class="alert alert-info mt-3 mb-0">

                                        This is a published examination
                                        result. Result information is
                                        available in read-only mode.

                                    </div>

                                </div>

                            </div>

                            <div class="modal-footer">

                                <button
                                    class="btn btn-secondary"
                                    @click="closeDetails"
                                >
                                    Close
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

    name: 'StudentResults',

    components: {

        Navbar,

        Sidebar

    },

    data() {

        return {

            // Result Information

            results: [],

            pendingResults: [],

            statistics: {},


            // Filter Information

            courses: [],

            examTypes: [],

            search: '',

            courseFilter: '',

            examTypeFilter: '',


            // Loading and Error States

            loading: false,

            loadFailed: false,

            errorMessage: '',

            resultsLoading: false,

            resultsError: '',

            pageRequestId: 0,

            resultsRequestId: 0,


            // Detailed Result Modal

            showDetailsModal: false,

            detailsLoading: false,

            detailsError: '',

            selectedResult: null,

            rubricResults: [],

            totalQuestions: 0,

            evaluatedQuestions: 0,

            detailsRequestId: 0,

            componentActive: true

        }

    },

    computed: {

        // Performance Statistics Cards

        statisticsCards() {

            return [

                {

                    title: 'Completed Examinations',

                    value:
                        this.statistics.total_completed_examinations ?? 0,

                    color: 'text-dark'

                },

                {

                    title: 'Published Results',

                    value:
                        this.statistics.published_results ?? 0,

                    color: 'text-success'

                },

                {

                    title: 'Pending Evaluations',

                    value:
                        this.statistics.pending_evaluations ?? 0,

                    color: 'text-warning'

                },

                {

                    title: 'Awaiting Publication',

                    value:
                        this.statistics.unpublished_results ?? 0,

                    color: 'text-warning'

                },

                {

                    title: 'Average Percentage',

                    value: this.formatPercentage(
                        this.statistics.average_percentage
                    ),

                    color: 'text-primary'

                },

                {

                    title: 'Overall Percentage',

                    value: this.formatPercentage(
                        this.statistics.overall_percentage
                    ),

                    color: 'text-primary'

                },

                {

                    title: 'Highest Percentage',

                    value: this.formatPercentage(
                        this.statistics.highest_percentage
                    ),

                    color: 'text-success'

                },

                {

                    title: 'Lowest Percentage',

                    value: this.formatPercentage(
                        this.statistics.lowest_percentage
                    ),

                    color: 'text-secondary'

                }

            ]

        },


        // Detailed Result Information

        resultDetailFields() {

            const result = this.selectedResult

            if (!result) {

                return []

            }

            return [

                {

                    label: 'Booking ID',

                    value: `#${result.booking_id}`

                },

                {

                    label: 'Examination Type',

                    value: result.exam_type

                },

                {

                    label: 'Examination Date',

                    value: this.formatDate(result.exam_date)

                },

                {

                    label: 'Examination Time (IST)',

                    value:

                        this.formatTime(result.slot_time) +

                        ' - ' +

                        this.formatTime(result.end_time)

                },

                {

                    label: 'Examiner',

                    value: result.examiner_name

                },

                {

                    label: 'Duration',

                    value: `${result.duration} minutes`

                },

                {

                    label: 'Evaluation Date (IST)',

                    value: this.formatUtcDateTime(
                        result.evaluation_date
                    )

                },

                {

                    label: 'Result Status',

                    value: 'Published'

                }

            ]

        },


        // Total Rubric Weightage

        totalRubricWeightage() {

            return this.rubricResults.reduce(

                (total, item) =>

                    total + Number(item.weightage || 0),

                0

            )

        },


        // Total Maximum Rubric Marks

        totalRubricMaxMarks() {

            return this.rubricResults.reduce(

                (total, item) =>

                    total + Number(item.max_marks || 0),

                0

            )

        },


        // Total Awarded Rubric Marks

        totalRubricAwardedMarks() {

            if (

                this.rubricResults.some(

                    item => item.awarded_marks == null

                )

            ) {

                return '-'

            }

            return this.rubricResults.reduce(

                (total, item) =>

                    total + Number(item.awarded_marks || 0),

                0

            )

        }

    },

    async mounted() {

        await this.loadPage()

        // Open result directly when navigated
        // from My Bookings or Student Dashboard

        const bookingId = this.$route.query.booking_id

        if (

            this.componentActive &&

            !this.loadFailed &&

            bookingId &&

            /^[1-9]\d*$/.test(String(bookingId))

        ) {

            await this.viewResultDetails(bookingId)

        }

    },

    watch: {

        '$route.query.booking_id'(bookingId) {

            if (

                bookingId &&

                /^[1-9]\d*$/.test(String(bookingId))

            ) {

                this.viewResultDetails(bookingId)

            }

            else {

                this.closeDetails()

            }

        }

    },

    beforeUnmount() {

        this.componentActive = false

        this.pageRequestId++

        this.resultsRequestId++

        this.detailsRequestId++

    },

    methods: {

        // ==================================================
        // Load Complete Results Page
        // ==================================================

        async loadPage() {

            if (this.loading || this.resultsLoading) {

                return

            }

            const requestId = ++this.pageRequestId

            this.loading = true

            this.loadFailed = false

            this.errorMessage = ''

            this.resultsError = ''

            try {

                const [

                    statisticsResponse,

                    filtersResponse,

                    pendingResponse

                ] = await Promise.all([

                    api.get('/student/results/statistics'),

                    api.get('/student/results/filters'),

                    api.get('/student/results/pending')

                ])

                if (requestId !== this.pageRequestId) {

                    return

                }

                this.statistics = statisticsResponse.data

                this.courses = filtersResponse.data.courses || []

                this.examTypes = filtersResponse.data.exam_types || []

                this.pendingResults = pendingResponse.data

                await this.loadResults()

            }

            catch (error) {

                if (requestId !== this.pageRequestId) {

                    return

                }

                this.loadFailed = true

                if (!this.handleAuthError(error)) {

                    this.errorMessage =

                        error.response?.data?.message ||

                        'Unable to load examination results.'

                }

            }

            finally {

                if (requestId === this.pageRequestId) {

                    this.loading = false

                }

            }

        },


        // ==================================================
        // Retrieve Published Results
        // ==================================================

        async loadResults() {

            if (this.resultsLoading) {

                return

            }

            const requestId = ++this.resultsRequestId

            this.resultsLoading = true

            this.resultsError = ''

            const params = {}

            if (this.search) {

                params.search = this.search

            }

            if (this.courseFilter) {

                params.course_id = this.courseFilter

            }

            if (this.examTypeFilter) {

                params.exam_type = this.examTypeFilter

            }

            try {

                const response = await api.get(

                    '/student/results',

                    { params }

                )

                if (requestId !== this.resultsRequestId) {

                    return

                }

                this.results = response.data

            }

            catch (error) {

                if (requestId !== this.resultsRequestId) {

                    return

                }

                this.results = []

                if (!this.handleAuthError(error)) {

                    this.resultsError =

                        error.response?.data?.message ||

                        'Unable to retrieve published results.'

                }

            }

            finally {

                if (requestId === this.resultsRequestId) {

                    this.resultsLoading = false

                }

            }

        },


        // ==================================================
        // Reset Search and Filters
        // ==================================================

        async resetFilters() {

            if (this.resultsLoading) {

                return

            }

            this.search = ''

            this.courseFilter = ''

            this.examTypeFilter = ''

            await this.loadResults()

        },


        // ==================================================
        // Retrieve Individual Published Result
        // ==================================================

        async viewResultDetails(bookingId) {

            const requestId = ++this.detailsRequestId

            this.showDetailsModal = true

            this.detailsLoading = true

            this.detailsError = ''

            this.selectedResult = null

            this.rubricResults = []

            this.totalQuestions = 0

            this.evaluatedQuestions = 0

            try {

                const response = await api.get(

                    `/student/results/${bookingId}`

                )

                if (requestId !== this.detailsRequestId) {

                    return

                }

                const data = response.data

                this.selectedResult = data.result

                this.rubricResults = data.rubric_results || []

                this.totalQuestions = data.total_questions ?? 0

                this.evaluatedQuestions =

                    data.evaluated_questions ?? 0

            }

            catch (error) {

                if (requestId !== this.detailsRequestId) {

                    return

                }

                if (!this.handleAuthError(error)) {

                    this.detailsError =

                        error.response?.data?.message ||

                        'Unable to retrieve detailed result.'

                }

            }

            finally {

                if (requestId === this.detailsRequestId) {

                    this.detailsLoading = false

                }

            }

        },


        // ==================================================
        // Close Result Details
        // ==================================================

        closeDetails() {

            this.detailsRequestId++

            this.showDetailsModal = false

            this.detailsLoading = false

            this.detailsError = ''

            this.selectedResult = null

            this.rubricResults = []

            this.totalQuestions = 0

            this.evaluatedQuestions = 0

        },


        // ==================================================
        // Pending Result Status Badge
        // ==================================================

        pendingStatusClass(status) {

            const classes = {

                'Pending Evaluation':

                    'bg-warning text-dark',

                'Awaiting Publication':

                    'bg-info text-dark',

                'Published':

                    'bg-success'

            }

            return classes[status] || 'bg-secondary'

        },


        // ==================================================
        // Format Percentage
        // ==================================================

        formatPercentage(value) {

            if (value == null || value === '') {

                return '-'

            }

            const percentage = Number(value)

            if (!Number.isFinite(percentage)) {

                return '-'

            }

            return `${Number(percentage.toFixed(2))}%`

        },


        // ==================================================
        // Progress Bar Width
        // ==================================================

        progressWidth(value) {

            const percentage = Number(value) || 0

            return Math.min(

                100,

                Math.max(0, percentage)

            ) + '%'

        },


        // ==================================================
        // Format Examination Date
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
        // Format Examination Time
        // ==================================================

        formatTime(value) {

            return value

                ? String(value).substring(0, 5)

                : '-'

        },


        // ==================================================
        // Convert UTC Evaluation Timestamp to IST
        // ==================================================

        formatUtcDateTime(value) {

            if (!value) {

                return '-'

            }

            const timestampValue = String(value)

            const hasTimezone =

                /(?:Z|[+-]\d{2}:\d{2})$/i.test(timestampValue)

            const timestamp = new Date(

                hasTimezone

                    ? timestampValue

                    : timestampValue + 'Z'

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
