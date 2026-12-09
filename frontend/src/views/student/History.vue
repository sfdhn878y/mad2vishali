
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
                            Examination History
                        </h2>

                        <p class="text-muted mb-0">
                            View your previous examination records
                            and academic performance.
                        </p>

                    </div>

                    <div class="d-flex flex-wrap gap-2">

                        <button
                            class="btn btn-outline-primary"
                            :disabled="loading || historyLoading"
                            @click="loadPage"
                        >
                            Refresh History
                        </button>

                        <button
                            class="btn btn-gradex"
                            :disabled="loading || loadFailed || exportLoading || exportRequesting || !exportsLoaded || hasActiveExport || !statistics.total_records"
                            @click="requestExport"
                        >
                            {{ exportRequesting ? 'Requesting...' : hasActiveExport ? 'Export in progress...' : 'Export CSV' }}
                        </button>

                    </div>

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
                        aria-label="Close"
                        @click="infoMessage = ''"
                    ></button>

                </div>

                <!-- CSV Export History -->
                <div class="card gradex-card p-4 mb-4">
                    <div class="d-flex justify-content-between align-items-center mb-3">
                        <h5 class="mb-0">CSV Export History</h5>
                        <button class="btn btn-outline-primary btn-sm"
                            :disabled="exportLoading || exportRequesting"
                            @click="loadExports">Refresh Exports</button>
                    </div>
                    <p class="small text-muted">Exports include all examination history, regardless of filters. Unpublished marks are excluded.</p>
                    <div v-if="exportError" class="alert alert-danger">{{ exportError }}</div>
                    <p v-if="exportLoading && !exportsLoaded" class="text-muted">Loading exports...</p>
                    <p v-else-if="exportsLoaded && !exportJobs.length" class="text-muted mb-0">No exports requested yet.</p>
                    <div v-if="exportJobs.length" class="table-responsive">
                        <table class="table table-bordered gradex-table align-middle mb-0">
                            <thead><tr><th>Export ID</th><th>Requested (IST)</th><th>Status</th><th>Message</th><th>Action</th></tr></thead>
                            <tbody>
                                <tr v-for="job in exportJobs" :key="job.id">
                                    <td>#{{ job.id }}</td>
                                    <td>{{ formatUtcDateTime(job.created_at) }}</td>
                                    <td><span class="badge text-capitalize" :class="exportStatusClass(job.status)">{{ job.status }}</span></td>
                                    <td>{{ job.message }}</td>
                                    <td><button v-if="job.download_available" class="btn btn-gradex btn-sm"
                                        :disabled="downloadingExportId !== null" @click="downloadExport(job.id)">
                                        {{ downloadingExportId === job.id ? 'Downloading...' : 'Download' }}
                                    </button><span v-else class="text-muted">-</span></td>
                                </tr>
                            </tbody>
                        </table>
                    </div>
                </div>

                <!-- Loading State -->

                <div
                    v-if="loading"
                    class="alert alert-info"
                >
                    Loading examination history...
                </div>

                <!-- Failed Request -->

                <div
                    v-else-if="loadFailed"
                    class="card gradex-card p-5 text-center"
                >

                    <h5>Unable to Load History</h5>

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
                                    {{ stat.value }}
                                </h3>

                            </div>

                        </div>

                    </div>

                    <!-- Historical Performance -->

                    <div class="card gradex-card p-4 mb-4">

                        <h5 class="mb-4">
                            Historical Performance Summary
                        </h5>

                        <div class="row g-4">

                            <div
                                v-for="field in performanceFields"
                                :key="field.label"
                                class="col-6 col-lg-4"
                            >

                                <small class="text-muted">
                                    {{ field.label }}
                                </small>

                                <h5 class="mt-2 mb-0">
                                    {{ field.value }}
                                </h5>

                            </div>

                        </div>

                        <div
                            v-if="statistics.overall_percentage != null"
                            class="progress mt-4"
                            style="height: 10px;"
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

                        <p class="small text-muted mt-3 mb-0">

                            Performance statistics include published
                            examination results only and are independent
                            of the selected history filters.

                        </p>

                    </div>

                    <!-- Search and Filters -->

                    <div class="card gradex-card p-4 mb-4">

                        <h5 class="mb-3">
                            Search and Filter History
                        </h5>

                        <form @submit.prevent="loadHistory">

                            <div class="row g-3">

                                <!-- Search -->

                                <div class="col-12">

                                    <label class="form-label">
                                        Search Examination
                                    </label>

                                    <input
                                        type="text"
                                        class="form-control"
                                        v-model.trim="search"
                                        placeholder="Search examination, course name or course code..."
                                    />

                                </div>

                                <!-- Course Filter -->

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

                                <!-- Examination Type Filter -->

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

                                <!-- Booking Status Filter -->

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

                                        <option
                                            v-for="status in bookingStatuses"
                                            :key="status"
                                            :value="status"
                                        >
                                            {{ status }}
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
                                        v-model="evaluationStatusFilter"
                                    >

                                        <option value="">
                                            All Evaluation Statuses
                                        </option>

                                        <option
                                            v-for="status in evaluationStatuses"
                                            :key="status"
                                            :value="status"
                                        >
                                            {{ status }}
                                        </option>

                                    </select>

                                </div>

                                <!-- Start Date -->

                                <div class="col-md-6">

                                    <label class="form-label">
                                        Examination Start Date
                                    </label>

                                    <input
                                        type="date"
                                        class="form-control"
                                        v-model="startDate"
                                        :max="endDate || undefined"
                                    />

                                </div>

                                <!-- End Date -->

                                <div class="col-md-6">

                                    <label class="form-label">
                                        Examination End Date
                                    </label>

                                    <input
                                        type="date"
                                        class="form-control"
                                        v-model="endDate"
                                        :min="startDate || undefined"
                                    />

                                </div>

                                <!-- Available Date Range -->

                                <div
                                    v-if="earliestExamDate && latestExamDate"
                                    class="col-12"
                                >

                                    <small class="text-muted">

                                        Available examination records:

                                        {{ formatDate(earliestExamDate) }}

                                        to

                                        {{ formatDate(latestExamDate) }}

                                    </small>

                                </div>

                                <!-- Filter Buttons -->

                                <div class="col-12">

                                    <div class="d-flex flex-wrap gap-2">

                                        <button
                                            type="submit"
                                            class="btn btn-gradex"
                                            :disabled="historyLoading"
                                        >
                                            Apply Filters
                                        </button>

                                        <button
                                            type="button"
                                            class="btn btn-outline-secondary"
                                            :disabled="historyLoading"
                                            @click="resetFilters"
                                        >
                                            Reset Filters
                                        </button>

                                    </div>

                                </div>

                            </div>

                        </form>

                    </div>

                    <!-- History Heading -->

                    <div class="d-flex flex-wrap justify-content-between
                                align-items-center gap-2 mb-3">

                        <h5 class="mb-0">
                            Examination History Records
                        </h5>

                        <small class="text-muted">

                            Showing {{ matchingRecords }} record(s)

                        </small>

                    </div>

                    <!-- History Loading -->

                    <div
                        v-if="historyLoading"
                        class="alert alert-info"
                    >
                        Loading history records...
                    </div>

                    <!-- History Error -->

                    <div
                        v-else-if="historyError"
                        class="alert alert-danger"
                    >

                        {{ historyError }}

                        <button
                            class="btn btn-outline-danger btn-sm ms-2"
                            @click="loadHistory"
                        >
                            Retry
                        </button>

                    </div>

                    <!-- Empty History -->

                    <div
                        v-else-if="history.length === 0"
                        class="card gradex-card p-5 text-center mb-4"
                    >

                        <h5>No Examination History Found</h5>

                        <p class="text-muted">

                            Completed and cancelled examinations
                            will appear here, or no records match
                            your selected filters.

                        </p>

                        <button
                            class="btn btn-outline-secondary align-self-center"
                            @click="resetFilters"
                        >
                            Clear Filters
                        </button>

                    </div>

                    <!-- History Records Table -->

                    <div
                        v-else
                        class="card gradex-card p-3 mb-4"
                    >

                        <div class="table-responsive">

                            <table class="table table-bordered
                                          gradex-table align-middle mb-0">

                                <thead>

                                    <tr>

                                        <th>Booking ID</th>

                                        <th>Examination</th>

                                        <th>Course</th>

                                        <th>Exam Date</th>

                                        <th>Examiner</th>

                                        <th>Booking Status</th>

                                        <th>Evaluation Status</th>

                                        <th>Marks</th>

                                        <th>Actions</th>

                                    </tr>

                                </thead>

                                <tbody>

                                    <tr
                                        v-for="record in history"
                                        :key="record.id"
                                    >

                                        <td>
                                            #{{ record.id }}
                                        </td>

                                        <td>

                                            <div class="fw-semibold">
                                                {{ record.exam_name }}
                                            </div>

                                            <small class="text-muted">
                                                {{ record.exam_type }}
                                            </small>

                                        </td>

                                        <td>

                                            {{ record.course_code }}

                                            <div class="small text-muted">
                                                {{ record.course_name }}
                                            </div>

                                        </td>

                                        <td>

                                            {{ formatDate(
                                                record.slot_date
                                            ) }}

                                            <div class="small text-muted">

                                                {{ formatTime(
                                                    record.slot_time
                                                ) }}

                                                -

                                                {{ formatTime(
                                                    record.end_time
                                                ) }}

                                            </div>

                                        </td>

                                        <td>
                                            {{ record.examiner_name }}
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

                                            <div v-if="record.result_available">

                                                <div class="fw-semibold">

                                                    {{ record.total_marks }}

                                                    /

                                                    {{ record.max_marks }}

                                                </div>

                                                <small class="text-success">

                                                    {{ formatPercentage(
                                                        record.percentage
                                                    ) }}

                                                </small>

                                            </div>

                                            <span
                                                v-else
                                                class="text-muted"
                                            >
                                                -
                                            </span>

                                        </td>

                                        <td>

                                            <button
                                                class="btn btn-gradex btn-sm"
                                                @click="viewHistoryDetails(
                                                    record.id
                                                )"
                                            >
                                                View Details
                                            </button>

                                        </td>

                                    </tr>

                                </tbody>

                            </table>

                        </div>

                    </div>

                    <!-- History Information -->

                    <div class="alert alert-info">

                        Examination history records are read-only.
                        Marks and examiner feedback are available
                        only after the administrator publishes results.

                    </div>

                </div>

                <!-- History Details Modal -->

                <div
                    v-if="showDetailsModal"
                    class="modal d-block"
                    tabindex="-1"
                    role="dialog"
                    aria-modal="true"
                    aria-label="Examination history details"
                    style="background: rgba(0, 0, 0, 0.5);"
                    @click.self="closeDetails"
                    @keydown.esc="closeDetails"
                >

                    <div class="modal-dialog modal-xl
                                modal-dialog-scrollable">

                        <div class="modal-content">

                            <!-- Modal Header -->

                            <div class="modal-header">

                                <h5 class="modal-title">
                                    Examination History Details
                                </h5>

                                <button
                                    type="button"
                                    class="btn-close"
                                    aria-label="Close"
                                    @click="closeDetails"
                                ></button>

                            </div>

                            <!-- Modal Body -->

                            <div class="modal-body">

                                <div
                                    v-if="detailsLoading"
                                    class="alert alert-info"
                                >
                                    Loading examination details...
                                </div>

                                <div
                                    v-else-if="detailsError"
                                    class="alert alert-danger"
                                >
                                    {{ detailsError }}
                                </div>

                                <div v-else-if="selectedRecord">

                                    <!-- Examination Heading -->

                                    <div class="d-flex flex-wrap
                                                justify-content-between
                                                align-items-start gap-2 mb-3">

                                        <div>

                                            <h4>
                                                {{ selectedRecord.exam_name }}
                                            </h4>

                                            <p class="text-muted mb-0">

                                                {{ selectedRecord.course_code }}

                                                -

                                                {{ selectedRecord.course_name }}

                                            </p>

                                        </div>

                                        <span
                                            class="badge"
                                            :class="bookingStatusClass(
                                                selectedRecord.booking_status
                                            )"
                                        >

                                            {{ selectedRecord.booking_status }}

                                        </span>

                                    </div>

                                    <!-- Booking Information -->

                                    <div class="bg-light rounded p-3 mb-4">

                                        <h5 class="mb-3">
                                            Examination Information
                                        </h5>

                                        <div class="row g-3">

                                            <div
                                                v-for="field in detailFields"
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

                                    </div>

                                    <!-- Examination Description -->

                                    <div
                                        v-if="selectedRecord.exam_description"
                                        class="mb-4"
                                    >

                                        <h5>
                                            Examination Description
                                        </h5>

                                        <p
                                            class="mb-0"
                                            style="white-space: pre-wrap;"
                                        >
                                            {{ selectedRecord.exam_description }}
                                        </p>

                                    </div>

                                    <!-- Cancelled Booking -->

                                    <div
                                        v-if="selectedRecord.booking_status === 'Cancelled'"
                                        class="alert alert-secondary"
                                    >

                                        This examination booking was
                                        cancelled. No evaluation result
                                        is available for this record.

                                    </div>

                                    <!-- Pending Evaluation -->

                                    <div
                                        v-else-if="selectedRecord.evaluation_status === 'Pending Evaluation'"
                                        class="alert alert-warning"
                                    >

                                        The examination is completed,
                                        but the examiner has not yet
                                        submitted the evaluation.

                                    </div>

                                    <!-- Awaiting Publication -->

                                    <div
                                        v-else-if="selectedRecord.evaluation_status === 'Awaiting Publication'"
                                        class="alert alert-info"
                                    >

                                        The evaluation has been completed.
                                        Marks and feedback will become
                                        available after result publication.

                                    </div>

                                    <!-- Published Result -->

                                    <div
                                        v-else-if="selectedRecord.result_available && resultDetails"
                                    >

                                        <h5 class="mb-3">
                                            Published Examination Result
                                        </h5>

                                        <!-- Result Summary -->

                                        <div class="row g-3 mb-4">

                                            <div class="col-md-4">

                                                <div class="bg-light rounded p-3">

                                                    <small class="text-muted">
                                                        Marks Obtained
                                                    </small>

                                                    <h3 class="mb-0">

                                                        {{ resultDetails.total_marks }}

                                                        /

                                                        {{ resultDetails.max_marks }}

                                                    </h3>

                                                </div>

                                            </div>

                                            <div class="col-md-4">

                                                <div class="bg-light rounded p-3">

                                                    <small class="text-muted">
                                                        Percentage
                                                    </small>

                                                    <h3 class="text-success mb-0">

                                                        {{ formatPercentage(
                                                            resultDetails.percentage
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

                                        <!-- Percentage Progress -->

                                        <div
                                            class="progress mb-4"
                                            style="height: 10px;"
                                        >

                                            <div
                                                class="progress-bar bg-success"
                                                :style="{
                                                    width: progressWidth(
                                                        resultDetails.percentage
                                                    )
                                                }"
                                            ></div>

                                        </div>

                                        <!-- Rubric Results -->

                                        <h5 class="mb-3">
                                            Rubric-wise Evaluation
                                        </h5>

                                        <div
                                            v-if="rubricResults.length === 0"
                                            class="alert alert-info"
                                        >
                                            No rubric records available.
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
                                                                {{ item.description }}
                                                            </small>

                                                        </td>

                                                        <td>
                                                            {{ item.weightage }}%
                                                        </td>

                                                        <td>
                                                            {{ item.max_marks }}
                                                        </td>

                                                        <td>

                                                            {{ item.awarded_marks ?? '-' }}

                                                        </td>

                                                        <td>

                                                            {{ formatPercentage(
                                                                item.percentage
                                                            ) }}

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
                                                                resultDetails.percentage
                                                            ) }}

                                                        </td>

                                                    </tr>

                                                </tfoot>

                                            </table>

                                        </div>

                                        <!-- Examiner Feedback -->

                                        <div class="bg-light rounded p-4 mt-4">

                                            <h5>
                                                Examiner Remarks and Feedback
                                            </h5>

                                            <p
                                                class="mb-0"
                                                style="white-space: pre-wrap;"
                                            >

                                                {{ resultDetails.remarks ||
                                                   'No additional feedback provided.' }}

                                            </p>

                                            <small class="text-muted d-block mt-3">

                                                Evaluation Date (IST):

                                                {{ formatUtcDateTime(
                                                    resultDetails.evaluation_date
                                                ) }}

                                            </small>

                                        </div>

                                    </div>

                                    <div
                                        v-else
                                        class="alert alert-info"
                                    >
                                        Result information is currently unavailable.
                                    </div>

                                    <!-- Read-Only Notice -->

                                    <div class="alert alert-info mt-4 mb-0">

                                        This is a read-only historical
                                        examination record.

                                    </div>

                                </div>

                            </div>

                            <!-- Modal Footer -->

                            <div class="modal-footer">

                                <button
                                    v-if="selectedRecord?.result_available"
                                    class="btn btn-gradex"
                                    @click="goToResult"
                                >
                                    Open Results Page
                                </button>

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

                

            </main>

        </div>

    </div>

</template>


<script>

import Navbar from '../../components/Navbar.vue'
import Sidebar from '../../components/Sidebar.vue'
import api from '../../services/api.js'

export default {

    name: 'StudentHistory',

    components: {

        Navbar,

        Sidebar

    },

    data() {

        return {

            // CSV Export State
            exportJobs: [],
            exportsLoaded: false,
            exportLoading: false,
            exportRequesting: false,
            exportError: '',
            exportTimer: null,
            downloadingExportId: null,

            // History Information

            history: [],

            statistics: {},

            matchingRecords: 0,


            // Filter Options

            courses: [],

            examTypes: [],

            bookingStatuses: [],

            evaluationStatuses: [],

            earliestExamDate: null,

            latestExamDate: null,


            // Selected Filters

            search: '',

            courseFilter: '',

            examTypeFilter: '',

            bookingStatusFilter: '',

            evaluationStatusFilter: '',

            startDate: '',

            endDate: '',


            // Loading and Error States

            loading: false,

            loadFailed: false,

            errorMessage: '',

            infoMessage: '',

            historyLoading: false,

            historyError: '',


            // Request Tracking

            pageRequestId: 0,

            historyRequestId: 0,

            detailsRequestId: 0,

            componentActive: true,


            // History Details Modal

            showDetailsModal: false,

            detailsLoading: false,

            detailsError: '',

            selectedRecord: null,

            resultDetails: null,

            rubricResults: [],

            totalQuestions: 0,

            evaluatedQuestions: 0

        }

    },

    computed: {

        hasActiveExport() {
            return this.exportJobs.some(job =>
                ['pending', 'processing'].includes(job.status)
            )
        },

        // ==================================================
        // History Statistics Cards
        // ==================================================

        statisticsCards() {

            return [

                {

                    title: 'Total History Records',

                    value:
                        this.statistics.total_records ?? 0,

                    color: 'text-dark'

                },

                {

                    title: 'Completed Examinations',

                    value:
                        this.statistics.completed_bookings ?? 0,

                    color: 'text-success'

                },

                {

                    title: 'Cancelled Bookings',

                    value:
                        this.statistics.cancelled_bookings ?? 0,

                    color: 'text-danger'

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

                    title: 'Highest Percentage',

                    value: this.formatPercentage(
                        this.statistics.highest_percentage
                    ),

                    color: 'text-success'

                }

            ]

        },


        // ==================================================
        // Historical Performance Fields
        // ==================================================

        performanceFields() {

            return [

                {

                    label: 'Total Unique Examinations',

                    value:
                        this.statistics.total_examinations ?? 0

                },

                {

                    label: 'Unique Completed Examinations',

                    value:
                        this.statistics.unique_completed_examinations ?? 0

                },

                {

                    label: 'Total Courses',

                    value:
                        this.statistics.total_courses ?? 0

                },

                {

                    label: 'Total Marks Obtained',

                    value:

                        `${this.statistics.total_marks_obtained ?? 0}` +

                        ' / ' +

                        `${this.statistics.total_max_marks ?? 0}`

                },

                {

                    label: 'Overall Percentage',

                    value: this.formatPercentage(
                        this.statistics.overall_percentage
                    )

                },

                {

                    label: 'Lowest Percentage',

                    value: this.formatPercentage(
                        this.statistics.lowest_percentage
                    )

                },

                {

                    label: 'Last Completed Examination',

                    value: this.formatDate(
                        this.statistics.last_completed_date
                    )

                }

            ]

        },


        // ==================================================
        // Individual History Record Fields
        // ==================================================

        detailFields() {

            const record = this.selectedRecord

            if (!record) {

                return []

            }

            return [

                {

                    label: 'Booking ID',

                    value: `#${record.id}`

                },

                {

                    label: 'Examination Type',

                    value: record.exam_type

                },

                {

                    label: 'Examination Date',

                    value: this.formatDate(
                        record.slot_date
                    )

                },

                {

                    label: 'Examination Time (IST)',

                    value:

                        this.formatTime(record.slot_time) +

                        ' - ' +

                        this.formatTime(record.end_time)

                },

                {

                    label: 'Duration',

                    value: `${record.duration} minutes`

                },

                {

                    label: 'Examiner',

                    value: record.examiner_name

                },

                {

                    label: 'Booking Date (IST)',

                    value: this.formatUtcDateTime(
                        record.booking_date
                    )

                },

                {

                    label: 'Booking Status',

                    value: record.booking_status

                },

                {

                    label: 'Evaluation Status',

                    value: record.evaluation_status

                },

                {

                    label: 'Maximum Marks',

                    value: record.max_marks ?? '-'

                }

            ]

        },


        // ==================================================
        // Total Rubric Weightage
        // ==================================================

        totalRubricWeightage() {

            return this.rubricResults.reduce(

                (total, item) =>

                    total + Number(item.weightage || 0),

                0

            )

        },


        // ==================================================
        // Total Maximum Rubric Marks
        // ==================================================

        totalRubricMaxMarks() {

            return this.rubricResults.reduce(

                (total, item) =>

                    total + Number(item.max_marks || 0),

                0

            )

        },


        // ==================================================
        // Total Awarded Rubric Marks
        // ==================================================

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

        await Promise.all([this.loadPage(), this.loadExports()])

        const bookingId = this.$route.query.booking_id

        if (

            this.componentActive &&

            !this.loadFailed &&

            bookingId &&

            /^[1-9]\d*$/.test(String(bookingId))

        ) {

            await this.viewHistoryDetails(bookingId)

        }

    },

    watch: {

        '$route.query.booking_id'(bookingId) {

            if (

                bookingId &&

                /^[1-9]\d*$/.test(String(bookingId))

            ) {

                this.viewHistoryDetails(bookingId)

            }

            else {

                this.closeDetails()

            }

        }

    },

    beforeUnmount() {

        this.componentActive = false
        clearTimeout(this.exportTimer)

        this.pageRequestId++

        this.historyRequestId++

        this.detailsRequestId++

    },

    methods: {

        // ==================================================
        // Load Complete History Page
        // ==================================================

        async loadPage() {

            if (this.loading || this.historyLoading) {

                return

            }

            const requestId = ++this.pageRequestId

            this.loading = true

            this.loadFailed = false

            this.errorMessage = ''

            this.infoMessage = ''

            this.historyError = ''

            try {

                const [

                    statisticsResponse,

                    filtersResponse

                ] = await Promise.all([

                    api.get('/student/history/statistics'),

                    api.get('/student/history/filters')

                ])

                if (requestId !== this.pageRequestId) {

                    return

                }

                this.statistics = statisticsResponse.data

                const filters = filtersResponse.data

                this.courses = filters.courses || []

                this.examTypes = filters.exam_types || []

                this.bookingStatuses =
                    filters.booking_statuses || []

                this.evaluationStatuses =
                    filters.evaluation_statuses || []

                this.earliestExamDate =
                    filters.earliest_exam_date || null

                this.latestExamDate =
                    filters.latest_exam_date || null

                await this.loadHistory()

            }

            catch (error) {

                if (requestId !== this.pageRequestId) {

                    return

                }

                this.loadFailed = true

                if (!this.handleAuthError(error)) {

                    this.errorMessage =

                        error.response?.data?.message ||

                        'Unable to load examination history.'

                }

            }

            finally {

                if (requestId === this.pageRequestId) {

                    this.loading = false

                }

            }

        },


        // ==================================================
        // Validate Date Range
        // ==================================================

        validateDateRange() {

            if (

                this.startDate &&

                this.endDate &&

                this.startDate > this.endDate

            ) {

                this.historyError =

                    'Start date cannot be later than end date.'

                return false

            }

            return true

        },


        // ==================================================
        // Retrieve Filtered History Records
        // ==================================================

        async loadHistory() {

            if (this.historyLoading) {

                return

            }

            this.historyError = ''

            if (!this.validateDateRange()) {

                return

            }

            const requestId = ++this.historyRequestId

            this.historyLoading = true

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

            if (this.bookingStatusFilter) {

                params.booking_status =
                    this.bookingStatusFilter

            }

            if (this.evaluationStatusFilter) {

                params.evaluation_status =
                    this.evaluationStatusFilter

            }

            if (this.startDate) {

                params.start_date = this.startDate

            }

            if (this.endDate) {

                params.end_date = this.endDate

            }

            try {

                const response = await api.get(

                    '/student/history',

                    { params }

                )

                if (requestId !== this.historyRequestId) {

                    return

                }

                this.history = response.data.history || []

                this.matchingRecords =

                    response.data.matching_records ??

                    this.history.length

            }

            catch (error) {

                if (requestId !== this.historyRequestId) {

                    return

                }

                this.history = []

                this.matchingRecords = 0

                if (!this.handleAuthError(error)) {

                    this.historyError =

                        error.response?.data?.message ||

                        'Unable to retrieve examination history.'

                }

            }

            finally {

                if (requestId === this.historyRequestId) {

                    this.historyLoading = false

                }

            }

        },


        // ==================================================
        // Reset All Filters
        // ==================================================

        async resetFilters() {

            if (this.historyLoading) {

                return

            }

            this.search = ''

            this.courseFilter = ''

            this.examTypeFilter = ''

            this.bookingStatusFilter = ''

            this.evaluationStatusFilter = ''

            this.startDate = ''

            this.endDate = ''

            await this.loadHistory()

        },


        // ==================================================
        // Retrieve Individual History Record
        // ==================================================

        async viewHistoryDetails(bookingId) {

            const requestId = ++this.detailsRequestId

            this.showDetailsModal = true

            this.detailsLoading = true

            this.detailsError = ''

            this.selectedRecord = null

            this.resultDetails = null

            this.rubricResults = []

            this.totalQuestions = 0

            this.evaluatedQuestions = 0

            try {

                const response = await api.get(

                    `/student/history/${bookingId}`

                )

                if (requestId !== this.detailsRequestId) {

                    return

                }

                const data = response.data

                this.selectedRecord = data.history_record

                this.resultDetails = data.result_details

                this.rubricResults = data.rubric_results || []

                this.totalQuestions =
                    data.total_questions ?? 0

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

                        'Unable to retrieve history details.'

                }

            }

            finally {

                if (requestId === this.detailsRequestId) {

                    this.detailsLoading = false

                }

            }

        },


        // ==================================================
        // Close History Details
        // ==================================================

        closeDetails() {

            this.detailsRequestId++

            this.showDetailsModal = false

            this.detailsLoading = false

            this.detailsError = ''

            this.selectedRecord = null

            this.resultDetails = null

            this.rubricResults = []

            this.totalQuestions = 0

            this.evaluatedQuestions = 0

        },


        // ==================================================
        // Navigate to Published Result
        // ==================================================

        goToResult() {

            if (!this.selectedRecord?.result_available) {

                return

            }

            const bookingId = this.selectedRecord.id

            this.closeDetails()

            this.$router.push({

                path: '/student/results',

                query: {

                    booking_id: bookingId

                }

            })

        },


        // ==================================================
        // CSV Export
        // ==================================================

        async loadExports() {
            if (!this.componentActive || this.exportLoading) return
            clearTimeout(this.exportTimer)
            this.exportLoading = true
            this.exportError = ''
            try {
                const response = await api.get('/student/exports')
                if (!this.componentActive) return
                this.exportJobs = response.data.exports || []
                this.exportsLoaded = true
            } catch (error) {
                if (!this.componentActive) return
                if (!this.handleAuthError(error)) {
                    this.exportError = error.response?.data?.message || 'Unable to load CSV exports. Please refresh.'
                }
            } finally {
                if (this.componentActive) {
                    this.exportLoading = false
                    if (this.hasActiveExport) {
                        this.exportTimer = setTimeout(() => this.loadExports(), 3000)
                    }
                }
            }
        },

        async requestExport() {
            if (this.exportRequesting || this.hasActiveExport || this.exportLoading) return
            this.exportRequesting = true
            this.exportError = ''
            this.infoMessage = ''
            try {
                const response = await api.post('/student/exports', {})
                if (!this.componentActive) return
                this.infoMessage = response.data.message || 'CSV export requested.'
                const job = response.data.export_job
                if (job) this.exportJobs = [job, ...this.exportJobs.filter(item => item.id !== job.id)]
            } catch (error) {
                if (!this.componentActive) return
                if (!this.handleAuthError(error)) {
                    this.infoMessage = error.response?.data?.message || 'Unable to request CSV export.'
                }
            } finally {
                if (this.componentActive) {
                    this.exportRequesting = false
                    await this.loadExports()
                }
            }
        },

        async downloadExport(jobId) {
            if (this.downloadingExportId !== null) return
            this.downloadingExportId = jobId
            this.exportError = ''
            try {
                const response = await api.get(`/student/exports/${jobId}/download`, { responseType: 'blob' })
                if (!this.componentActive) return
                const url = URL.createObjectURL(response.data)
                const link = document.createElement('a')
                link.href = url
                link.download = `examination_history_${jobId}.csv`
                document.body.appendChild(link)
                link.click()
                link.remove()
                setTimeout(() => URL.revokeObjectURL(url), 1000)
            } catch (error) {
                if (!this.componentActive) return
                if (!this.handleAuthError(error)) {
                    this.exportError = 'Unable to download CSV. Please refresh exports and try again.'
                }
            } finally {
                if (this.componentActive) this.downloadingExportId = null
            }
        },

        exportStatusClass(status) {
            return ({ pending: 'bg-warning text-dark', processing: 'bg-info text-dark', completed: 'bg-success', failed: 'bg-danger' })[status] || 'bg-secondary'
        },

        // ==================================================
        // Booking Status Badge
        // ==================================================

        bookingStatusClass(status) {

            const classes = {

                'Completed': 'bg-success',

                'Cancelled': 'bg-danger',

                'Booked': 'bg-primary'

            }

            return classes[status] || 'bg-secondary'

        },


        // ==================================================
        // Evaluation Status Badge
        // ==================================================

        evaluationStatusClass(status) {

            const classes = {

                'Published':

                    'bg-success',

                'Pending Evaluation':

                    'bg-warning text-dark',

                'Awaiting Publication':

                    'bg-info text-dark',

                'Not Applicable':

                    'bg-secondary'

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
        // Calculate Progress Bar Width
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
        // Convert UTC Timestamp to IST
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
