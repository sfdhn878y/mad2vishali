
<template>

    <div class="min-vh-100">

        <Navbar role="Admin" />

        <div class="d-flex flex-column flex-md-row">

            <Sidebar role="Admin" />

            <main class="gradex-content">

                <!-- Page Heading -->

                <div class="d-flex flex-wrap justify-content-between
                            align-items-center gap-3 mb-4">

                    <div>

                        <h2 class="gradex-page-title">
                            Results Publication
                        </h2>

                        <p class="text-muted mb-0">
                            Review student evaluations and publish examination results.
                        </p>

                    </div>

                    <button
                        class="btn btn-outline-primary"
                        :disabled="loading || publishing"
                        @click="loadPage"
                    >
                        Refresh
                    </button>

                </div>


                <!-- Success Message -->

                <div
                    v-if="successMessage"
                    class="alert alert-success alert-dismissible"
                >

                    {{ successMessage }}

                    <button
                        class="btn-close"
                        aria-label="Close"
                        @click="successMessage = ''"
                    ></button>

                </div>


                <!-- Error Message -->

                <div
                    v-if="errorMessage"
                    class="alert alert-danger alert-dismissible"
                >

                    {{ errorMessage }}

                    <button
                        class="btn-close"
                        aria-label="Close"
                        @click="errorMessage = ''"
                    ></button>

                </div>


                <!-- Statistics Cards -->

                <div class="row g-3 mb-4">

                    <div
                        v-for="stat in statisticsCards"
                        :key="stat.title"
                        class="col-6 col-lg-4 col-xl-2"
                    >

                        <div class="card gradex-card p-3 h-100">

                            <p class="text-muted small mb-2">
                                {{ stat.title }}
                            </p>

                            <h3 :class="stat.color" class="mb-0">
                                {{ stat.value }}
                            </h3>

                        </div>

                    </div>

                </div>


                <!-- Overall Evaluation Progress -->

                <div class="card gradex-card p-4 mb-4">

                    <h5 class="mb-3">
                        Overall Evaluation Progress
                    </h5>

                    <div class="row g-3 mb-3">

                        <div class="col-6 col-md-3">

                            <small class="text-muted">
                                Completed Bookings
                            </small>

                            <h4 class="mt-1">
                                {{ statistics.completed_bookings }}
                            </h4>

                        </div>

                        <div class="col-6 col-md-3">

                            <small class="text-muted">
                                Evaluated Bookings
                            </small>

                            <h4 class="text-success mt-1">
                                {{ statistics.evaluated_bookings }}
                            </h4>

                        </div>

                        <div class="col-6 col-md-3">

                            <small class="text-muted">
                                Pending Evaluations
                            </small>

                            <h4 class="text-warning mt-1">
                                {{ statistics.pending_evaluations }}
                            </h4>

                        </div>

                        <div class="col-6 col-md-3">

                            <small class="text-muted">
                                Invalid Evaluations
                            </small>

                            <h4 class="text-danger mt-1">
                                {{ statistics.invalid_evaluations }}
                            </h4>

                        </div>

                    </div>

                    <div class="d-flex justify-content-between mb-2">

                        <span>Evaluation Progress</span>

                        <strong>
                            {{ statistics.evaluation_progress }}%
                        </strong>

                    </div>

                    <div class="progress" style="height: 14px">

                        <div
                            class="progress-bar bg-success"
                            :style="{
                                width: progressWidth(
                                    statistics.evaluation_progress
                                )
                            }"
                        ></div>

                    </div>

                </div>


                <!-- Search and Filters -->

                <div class="card gradex-card p-4 mb-4">

                    <h5 class="mb-3">
                        Search and Filter Results
                    </h5>

                    <form @submit.prevent="loadResults">

                        <fieldset :disabled="loading || publishing">

                            <div class="row g-3">

                                <div class="col-md-6">

                                    <label class="form-label">
                                        Search
                                    </label>

                                    <input
                                        type="text"
                                        class="form-control"
                                        v-model.trim="filters.search"
                                        placeholder="Search examination, course or examiner..."
                                    />

                                </div>

                                <div class="col-md-3">

                                    <label class="form-label">
                                        Course
                                    </label>

                                    <select
                                        class="form-select"
                                        v-model="filters.course_id"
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

                                <div class="col-md-3">

                                    <label class="form-label">
                                        Publication Status
                                    </label>

                                    <select
                                        class="form-select"
                                        v-model="filters.publication_status"
                                    >

                                        <option value="">
                                            All Statuses
                                        </option>

                                        <option
                                            v-for="status in filterOptions.publication_statuses"
                                            :key="status"
                                            :value="status"
                                        >
                                            {{ status }}
                                        </option>

                                    </select>

                                </div>

                                <div class="col-12 d-flex gap-2">

                                    <button
                                        type="submit"
                                        class="btn btn-gradex"
                                    >
                                        Apply Filters
                                    </button>

                                    <button
                                        type="button"
                                        class="btn btn-outline-secondary"
                                        @click="resetFilters"
                                    >
                                        Reset Filters
                                    </button>

                                </div>

                            </div>

                        </fieldset>

                    </form>

                </div>


                <!-- Examination Results -->

                <div class="d-flex justify-content-between
                            align-items-center mb-3">

                    <h5 class="mb-0">
                        Examination Results
                    </h5>

                    <small class="text-muted">
                        {{ matchingExaminations }} examination(s)
                    </small>

                </div>


                <!-- Loading State -->

                <div v-if="loading" class="alert alert-info">

                    Loading examination results...

                </div>


                <!-- Failed Request -->

                <div
                    v-else-if="loadFailed"
                    class="card gradex-card p-5 text-center"
                >

                    <h5>Unable to Load Results</h5>

                    <button
                        class="btn btn-gradex align-self-center mt-3"
                        @click="loadPage"
                    >
                        Retry
                    </button>

                </div>


                <!-- Empty State -->

                <div
                    v-else-if="examinations.length === 0"
                    class="card gradex-card p-5 text-center"
                >

                    <h5>No Examinations Found</h5>

                    <p class="text-muted mb-0">
                        No examinations match your selected filters.
                    </p>

                </div>


                <!-- Examination Cards -->

                <div v-else class="row g-3">

                    <div
                        v-for="exam in examinations"
                        :key="exam.id"
                        class="col-xl-6"
                    >

                        <div class="card gradex-card p-4 h-100">

                            <div class="d-flex flex-wrap
                                        justify-content-between
                                        align-items-start gap-2 mb-3">

                                <div>

                                    <h5 class="mb-1">
                                        {{ exam.exam_name }}
                                    </h5>

                                    <small class="text-muted">
                                        {{ exam.course_name }}
                                    </small>

                                </div>

                                <span
                                    class="badge"
                                    :class="statusClass(
                                        exam.publication_status
                                    )"
                                >
                                    {{ exam.publication_status }}
                                </span>

                            </div>

                            <p class="small mb-2">

                                <strong>Examiner:</strong>

                                {{ exam.examiner_name }}

                            </p>

                            <p class="small mb-2">

                                <strong>Examination Type:</strong>

                                {{ exam.exam_type }}

                            </p>

                            <p class="small mb-2">

                                <strong>Examination Period:</strong>

                                {{ formatDate(exam.exam_start_date) }}

                                -

                                {{ formatDate(exam.exam_end_date) }}

                            </p>

                            <p class="small mb-3">

                                <strong>Maximum Marks:</strong>

                                {{ exam.max_marks }}

                            </p>


                            <!-- Booking Statistics -->

                            <div class="row g-2 mb-3">

                                <div
                                    v-for="item in examStatistics(exam)"
                                    :key="item.title"
                                    class="col-4"
                                >

                                    <div class="summary-box">

                                        <small class="text-muted">
                                            {{ item.title }}
                                        </small>

                                        <h5
                                            class="mb-0 mt-1"
                                            :class="item.color"
                                        >
                                            {{ item.value }}
                                        </h5>

                                    </div>

                                </div>

                            </div>


                            <!-- Evaluation Progress -->

                            <div class="d-flex justify-content-between
                                        small mb-2">

                                <span>Evaluation Progress</span>

                                <strong>

                                    {{ exam.evaluated_bookings }}

                                    /

                                    {{ exam.completed_bookings }}

                                </strong>

                            </div>

                            <div class="progress mb-3">

                                <div
                                    class="progress-bar bg-success"
                                    :style="{
                                        width: progressWidth(
                                            exam.evaluation_progress
                                        )
                                    }"
                                >

                                    {{ exam.evaluation_progress }}%

                                </div>

                            </div>


                            <!-- Performance Summary -->

                            <div class="row g-2 mb-3">

                                <div class="col-4">

                                    <small class="text-muted">
                                        Average
                                    </small>

                                    <div class="fw-semibold">
                                        {{ formatPercentage(
                                            exam.average_percentage
                                        ) }}
                                    </div>

                                </div>

                                <div class="col-4">

                                    <small class="text-muted">
                                        Highest
                                    </small>

                                    <div class="fw-semibold text-success">
                                        {{ formatPercentage(
                                            exam.highest_percentage
                                        ) }}
                                    </div>

                                </div>

                                <div class="col-4">

                                    <small class="text-muted">
                                        Lowest
                                    </small>

                                    <div class="fw-semibold">
                                        {{ formatPercentage(
                                            exam.lowest_percentage
                                        ) }}
                                    </div>

                                </div>

                            </div>


                            <!-- Publication Permission -->

                            <div
                                class="alert small mb-3"
                                :class="
                                    exam.results_published || exam.can_publish
                                        ? 'alert-success'
                                        : 'alert-warning'
                                "
                            >

                                {{ exam.publication_message }}

                            </div>


                            <!-- Action Buttons -->

                            <div class="d-flex flex-wrap gap-2 mt-auto">

                                <button
                                    class="btn btn-outline-primary"
                                    :disabled="publishing"
                                    @click="openDetails(exam.id)"
                                >
                                    View Evaluations
                                </button>

                                <button
                                    class="btn btn-success"
                                    :disabled="
                                        publishing ||
                                        !exam.can_publish ||
                                        exam.results_published
                                    "
                                    @click="openPublishModal(exam)"
                                >

                                    {{ exam.results_published
                                        ? 'Already Published'
                                        : 'Publish Results'
                                    }}

                                </button>

                            </div>

                        </div>

                    </div>

                </div>


                <!-- Examination Details Modal -->

                <div
                    v-if="showDetailsModal"
                    class="modal d-block modal-backdrop-custom"
                    role="dialog"
                    aria-modal="true"
                    aria-labelledby="resultDetailsTitle"
                    tabindex="-1"
                    @click.self="closeDetails"
                    @keydown.esc="closeDetails"
                >

                    <div class="modal-dialog modal-xl
                                modal-dialog-centered
                                modal-dialog-scrollable">

                        <div class="modal-content">

                            <div class="modal-header">

                                <h5
                                    id="resultDetailsTitle"
                                    class="modal-title"
                                >
                                    Examination Evaluations
                                </h5>

                                <button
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
                                    Loading examination details...
                                </div>

                                <div
                                    v-else-if="detailsError"
                                    class="alert alert-danger"
                                >
                                    {{ detailsError }}
                                </div>

                                <div v-else-if="selectedExam">

                                    <div class="d-flex flex-wrap
                                                justify-content-between
                                                gap-2 mb-3">

                                        <div>

                                            <h4>
                                                {{ selectedExam.exam_name }}
                                            </h4>

                                            <p class="text-muted mb-0">

                                                {{ selectedExam.course_name }}

                                                |

                                                {{ selectedExam.examiner_name }}

                                            </p>

                                        </div>

                                        <div>

                                            <span
                                                class="badge"
                                                :class="statusClass(
                                                    selectedExam.publication_status
                                                )"
                                            >
                                                {{ selectedExam.publication_status }}
                                            </span>

                                        </div>

                                    </div>


                                    <!-- Examination Summary -->

                                    <div class="row g-2 mb-4">

                                        <div
                                            v-for="item in examStatistics(selectedExam)"
                                            :key="item.title"
                                            class="col-6 col-md-4 col-xl-2"
                                        >

                                            <div class="summary-box">

                                                <small class="text-muted">
                                                    {{ item.title }}
                                                </small>

                                                <h5
                                                    class="mt-1 mb-0"
                                                    :class="item.color"
                                                >
                                                    {{ item.value }}
                                                </h5>

                                            </div>

                                        </div>

                                    </div>


                                    <!-- Rubric Information -->

                                    <h5 class="mb-3">
                                        Examination Rubric
                                    </h5>

                                    <div class="table-responsive mb-4">

                                        <table class="table table-bordered">

                                            <thead class="table-light">

                                                <tr>

                                                    <th>Question</th>

                                                    <th>Description</th>

                                                    <th>Maximum Marks</th>

                                                    <th>Weightage</th>

                                                </tr>

                                            </thead>

                                            <tbody>

                                                <tr
                                                    v-for="question in rubric"
                                                    :key="question.question_id"
                                                >

                                                    <td>
                                                        {{ question.question }}
                                                    </td>

                                                    <td>
                                                        {{ question.description || '-' }}
                                                    </td>

                                                    <td>
                                                        {{ question.max_marks }}
                                                    </td>

                                                    <td>
                                                        {{ question.weightage }}%
                                                    </td>

                                                </tr>

                                                <tr v-if="rubric.length === 0">

                                                    <td colspan="4"
                                                        class="text-center text-muted">

                                                        No rubric questions available.

                                                    </td>

                                                </tr>

                                            </tbody>

                                            <tfoot v-if="rubric.length">

                                                <tr class="fw-semibold">

                                                    <td colspan="2">
                                                        Total
                                                    </td>

                                                    <td>
                                                        {{ totalRubricMarks }}
                                                    </td>

                                                    <td>
                                                        {{ totalRubricWeightage }}%
                                                    </td>

                                                </tr>

                                            </tfoot>

                                        </table>

                                    </div>


                                    <!-- Evaluation Filters -->

                                    <h5 class="mb-3">
                                        Student Evaluations
                                    </h5>

                                    <form
                                        class="row g-2 mb-3"
                                        @submit.prevent="loadEvaluations"
                                    >

                                        <div class="col-md-6">

                                            <input
                                                type="text"
                                                class="form-control"
                                                v-model.trim="evaluationFilters.search"
                                                placeholder="Search student or examiner..."
                                                aria-label="Search evaluations"
                                                :disabled="evaluationsLoading"
                                            />

                                        </div>

                                        <div class="col-md-4">

                                            <select
                                                class="form-select"
                                                v-model="evaluationFilters.evaluation_status"
                                                aria-label="Evaluation status"
                                                :disabled="evaluationsLoading"
                                            >

                                                <option value="">
                                                    All Evaluation Statuses
                                                </option>

                                                <option
                                                    v-for="status in filterOptions.evaluation_statuses"
                                                    :key="status"
                                                    :value="status"
                                                >
                                                    {{ status }}
                                                </option>

                                            </select>

                                        </div>

                                        <div class="col-md-2">

                                            <button
                                                type="submit"
                                                class="btn btn-gradex w-100"
                                                :disabled="evaluationsLoading"
                                            >
                                                Filter
                                            </button>

                                        </div>

                                    </form>

                                    <div
                                        v-if="evaluationsLoading"
                                        class="alert alert-info"
                                    >
                                        Loading student evaluations...
                                    </div>

                                    <div
                                        v-else-if="evaluationError"
                                        class="alert alert-danger"
                                    >
                                        {{ evaluationError }}
                                    </div>

                                    <div
                                        v-else-if="evaluations.length === 0"
                                        class="alert alert-light border"
                                    >
                                        No matching student evaluations found.
                                    </div>


                                    <!-- Evaluation Table -->

                                    <div v-else class="table-responsive">

                                        <table class="table table-hover
                                                      gradex-table align-middle">

                                            <thead>

                                                <tr>

                                                    <th>Student</th>

                                                    <th>Examiner</th>

                                                    <th>Exam Date</th>

                                                    <th>Booking Status</th>

                                                    <th>Evaluation Status</th>

                                                    <th>Marks</th>

                                                    <th>Percentage</th>

                                                    <th>Remarks</th>

                                                </tr>

                                            </thead>

                                            <tbody>

                                                <tr
                                                    v-for="evaluation in evaluations"
                                                    :key="evaluation.id"
                                                >

                                                    <td>

                                                        <div class="fw-semibold">
                                                            {{ evaluation.student_name }}
                                                        </div>

                                                        <small class="text-muted">
                                                            {{ evaluation.student_email }}
                                                        </small>

                                                    </td>

                                                    <td>
                                                        {{ evaluation.examiner_name }}
                                                    </td>

                                                    <td>
                                                        {{ formatDate(
                                                            evaluation.slot_date
                                                        ) }}
                                                    </td>

                                                    <td>

                                                        <span
                                                            class="badge"
                                                            :class="statusClass(
                                                                evaluation.booking_status
                                                            )"
                                                        >
                                                            {{ evaluation.booking_status }}
                                                        </span>

                                                    </td>

                                                    <td>

                                                        <span
                                                            class="badge"
                                                            :class="statusClass(
                                                                evaluation.evaluation_status
                                                            )"
                                                        >
                                                            {{ evaluation.evaluation_status }}
                                                        </span>

                                                    </td>

                                                    <td>

                                                        {{ evaluation.total_marks != null

                                                            ? `${evaluation.total_marks}/${selectedExam.max_marks}`

                                                            : '-'

                                                        }}

                                                    </td>

                                                    <td>

                                                        {{ formatPercentage(
                                                            evaluation.percentage
                                                        ) }}

                                                    </td>

                                                    <td class="remarks-cell">

                                                        {{ evaluation.remarks || '-' }}

                                                    </td>

                                                </tr>

                                            </tbody>

                                        </table>

                                    </div>

                                    <p class="small text-muted">

                                        Showing {{ matchingEvaluations }}
                                        evaluation record(s).

                                    </p>


                                    <!-- Publication Message -->

                                    <div
                                        class="alert mb-0"
                                        :class="
                                            selectedExam.can_publish ||
                                            selectedExam.results_published

                                                ? 'alert-success'

                                                : 'alert-warning'
                                        "
                                    >

                                        <strong>Publication Status:</strong>

                                        {{ selectedExam.publication_message }}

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

                                <button
                                    v-if="selectedExam"
                                    class="btn btn-success"
                                    :disabled="
                                        !selectedExam.can_publish ||
                                        selectedExam.results_published ||
                                        publishing ||
                                        detailsLoading ||
                                        evaluationsLoading
                                    "
                                    @click="publishFromDetails"
                                >
                                    Publish Results
                                </button>

                            </div>

                        </div>

                    </div>

                </div>


                <!-- Publication Confirmation Modal -->

                <div
                    v-if="showPublishModal"
                    class="modal d-block modal-backdrop-custom"
                    role="dialog"
                    aria-modal="true"
                    aria-labelledby="publishResultsTitle"
                    tabindex="-1"
                    @click.self="closePublishModal"
                    @keydown.esc="closePublishModal"
                >

                    <div class="modal-dialog modal-dialog-centered">

                        <div class="modal-content">

                            <div class="modal-header">

                                <h5
                                    id="publishResultsTitle"
                                    class="modal-title"
                                >
                                    Confirm Result Publication
                                </h5>

                                <button
                                    class="btn-close"
                                    aria-label="Close"
                                    :disabled="publishing"
                                    @click="closePublishModal"
                                ></button>

                            </div>

                            <form @submit.prevent="publishResults">

                                <div class="modal-body">

                                    <div
                                        v-if="publishError"
                                        class="alert alert-danger"
                                    >
                                        {{ publishError }}
                                    </div>

                                    <div
                                        v-if="publishExam"
                                        class="summary-box mb-3"
                                    >

                                        <h5>
                                            {{ publishExam.exam_name }}
                                        </h5>

                                        <p class="mb-2">

                                            <strong>Course:</strong>

                                            {{ publishExam.course_name }}

                                        </p>

                                        <p class="mb-2">

                                            <strong>Completed Bookings:</strong>

                                            {{ publishExam.completed_bookings }}

                                        </p>

                                        <p class="mb-0">

                                            <strong>Evaluated Bookings:</strong>

                                            {{ publishExam.evaluated_bookings }}

                                        </p>

                                    </div>

                                    <div class="alert alert-warning">

                                        <strong>Important:</strong>

                                        <ul class="mb-0 mt-2">

                                            <li>
                                                Students will be able to view
                                                their marks and remarks.
                                            </li>

                                            <li>
                                                The examination status will
                                                become Completed.
                                            </li>

                                            <li>
                                                Examiners will no longer be
                                                allowed to edit evaluations.
                                            </li>

                                            <li>
                                                Students will receive result
                                                notifications.
                                            </li>

                                            <li>
                                                Publication cannot be undone
                                                through the application.
                                            </li>

                                        </ul>

                                    </div>

                                    <div class="form-check">

                                        <input
                                            id="confirmPublication"
                                            type="checkbox"
                                            class="form-check-input"
                                            v-model="publicationConfirmed"
                                            :disabled="publishing"
                                        />

                                        <label
                                            class="form-check-label"
                                            for="confirmPublication"
                                        >

                                            I have reviewed the evaluations
                                            and confirm result publication.

                                        </label>

                                    </div>

                                </div>

                                <div class="modal-footer">

                                    <button
                                        type="button"
                                        class="btn btn-secondary"
                                        :disabled="publishing"
                                        @click="closePublishModal"
                                    >
                                        Close
                                    </button>

                                    <button
                                        type="submit"
                                        class="btn btn-success"
                                        :disabled="
                                            publishing ||
                                            !publicationConfirmed ||
                                            !publishExam?.can_publish
                                        "
                                    >

                                        {{ publishing

                                            ? 'Publishing...'

                                            : 'Confirm Publication'

                                        }}

                                    </button>

                                </div>

                            </form>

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

    name: 'AdminResults',

    components: {

        Navbar,

        Sidebar

    },

    data() {

        return {

            examinations: [],

            matchingExaminations: 0,

            statistics: {

                total_examinations: 0,

                published_examinations: 0,

                unpublished_examinations: 0,

                ready_to_publish: 0,

                not_ready: 0,

                draft_examinations: 0,

                completed_bookings: 0,

                evaluated_bookings: 0,

                pending_evaluations: 0,

                invalid_evaluations: 0,

                published_results: 0,

                unpublished_results: 0,

                evaluation_progress: 0

            },

            filterOptions: {

                courses: [],

                publication_statuses: [],

                evaluation_statuses: []

            },

            filters: {

                search: '',

                course_id: '',

                publication_status: ''

            },

            loading: false,

            loadFailed: false,

            successMessage: '',

            errorMessage: '',


            // Examination Details

            showDetailsModal: false,

            selectedExam: null,

            detailsLoading: false,

            detailsError: '',

            detailsRequestId: 0,

            rubric: [],

            totalRubricMarks: 0,

            totalRubricWeightage: 0,


            // Student Evaluations

            evaluations: [],

            matchingEvaluations: 0,

            evaluationsLoading: false,

            evaluationError: '',

            evaluationRequestId: 0,

            evaluationFilters: {

                search: '',

                evaluation_status: ''

            },


            // Result Publication

            showPublishModal: false,

            publishExam: null,

            publicationConfirmed: false,

            publishing: false,

            publishError: '',

            componentActive: true

        }

    },

    computed: {

        statisticsCards() {

            return [

                {

                    title: 'Total Examinations',

                    value: this.statistics.total_examinations,

                    color: 'text-dark'

                },

                {

                    title: 'Published Examinations',

                    value: this.statistics.published_examinations,

                    color: 'text-success'

                },

                {

                    title: 'Ready to Publish',

                    value: this.statistics.ready_to_publish,

                    color: 'text-primary'

                },

                {

                    title: 'Evaluated Bookings',

                    value: this.statistics.evaluated_bookings,

                    color: 'text-success'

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

                }

            ]

        }

    },

    mounted() {

        this.loadPage()

    },

    beforeUnmount() {

        this.componentActive = false

        this.detailsRequestId++

        this.evaluationRequestId++

    },

    methods: {

        // ==================================================
        // Prepare Request Parameters
        // ==================================================

        buildParams(filters) {

            const params = {}

            for (const [key, value] of Object.entries(filters)) {

                if (value !== '' && value !== null) {

                    params[key] = value

                }

            }

            return params

        },


        // ==================================================
        // Load Results Page
        // ==================================================

        async loadPage() {

            if (this.loading || !this.componentActive) {

                return

            }

            this.loading = true

            this.loadFailed = false

            this.errorMessage = ''

            try {

                const [

                    resultsResponse,

                    statisticsResponse,

                    filtersResponse

                ] = await Promise.all([

                    api.get('/admin/results', {

                        params: this.buildParams(this.filters)

                    }),

                    api.get('/admin/results/statistics'),

                    api.get('/admin/results/filters')

                ])

                if (!this.componentActive) {

                    return

                }

                this.examinations =

                    resultsResponse.data.examinations || []

                this.matchingExaminations =

                    resultsResponse.data.matching_examinations ??

                    this.examinations.length

                this.statistics = statisticsResponse.data

                this.filterOptions = filtersResponse.data

            }

            catch (error) {

                if (!this.componentActive) {

                    return

                }

                this.loadFailed = true

                this.examinations = []

                this.matchingExaminations = 0

                if (!this.handleAuthError(error)) {

                    this.errorMessage =

                        error.response?.data?.message ||

                        'Unable to load examination results.'

                }

            }

            finally {

                this.loading = false

            }

        },


        // ==================================================
        // Load Filtered Results
        // ==================================================

        async loadResults() {

            if (this.loading || this.publishing) {

                return

            }

            this.loading = true

            this.loadFailed = false

            this.errorMessage = ''

            try {

                const response = await api.get(

                    '/admin/results',

                    {

                        params: this.buildParams(this.filters)

                    }

                )

                if (!this.componentActive) {

                    return

                }

                this.examinations =

                    response.data.examinations || []

                this.matchingExaminations =

                    response.data.matching_examinations ??

                    this.examinations.length

            }

            catch (error) {

                if (!this.componentActive) {

                    return

                }

                this.loadFailed = true

                this.examinations = []

                this.matchingExaminations = 0

                if (!this.handleAuthError(error)) {

                    this.errorMessage =

                        error.response?.data?.message ||

                        'Unable to retrieve filtered results.'

                }

            }

            finally {

                this.loading = false

            }

        },


        // ==================================================
        // Reset Filters
        // ==================================================

        async resetFilters() {

            if (this.loading || this.publishing) {

                return

            }

            this.filters = {

                search: '',

                course_id: '',

                publication_status: ''

            }

            await this.loadResults()

        },


        // ==================================================
        // Examination Statistics
        // ==================================================

        examStatistics(exam) {

            return [

                {

                    title: 'Total Bookings',

                    value: exam.total_bookings,

                    color: 'text-dark'

                },

                {

                    title: 'Active',

                    value: exam.active_bookings,

                    color: 'text-primary'

                },

                {

                    title: 'Completed',

                    value: exam.completed_bookings,

                    color: 'text-success'

                },

                {

                    title: 'Evaluated',

                    value: exam.evaluated_bookings,

                    color: 'text-success'

                },

                {

                    title: 'Pending',

                    value: exam.pending_evaluations,

                    color: 'text-warning'

                },

                {

                    title: 'Cancelled',

                    value: exam.cancelled_bookings,

                    color: 'text-danger'

                }

            ]

        },


        // ==================================================
        // Open Examination Details
        // ==================================================

        async openDetails(examId) {

            if (this.publishing) {

                return

            }

            const requestId = ++this.detailsRequestId

            this.evaluationRequestId++

            this.showDetailsModal = true

            this.detailsLoading = true

            this.detailsError = ''

            this.selectedExam = null

            this.rubric = []

            this.totalRubricMarks = 0

            this.totalRubricWeightage = 0

            this.evaluations = []

            this.matchingEvaluations = 0

            this.evaluationError = ''

            this.evaluationsLoading = false

            this.evaluationFilters = {

                search: '',

                evaluation_status: ''

            }

            this.$nextTick(() => {

                this.$el.querySelector(

                    '[aria-labelledby="resultDetailsTitle"]'

                )?.focus()

            })

            try {

                const response = await api.get(

                    `/admin/results/${examId}`

                )

                if (

                    !this.componentActive ||

                    requestId !== this.detailsRequestId

                ) {

                    return

                }

                this.selectedExam = response.data.examination

                this.rubric = response.data.rubric || []

                this.totalRubricMarks =

                    response.data.total_rubric_marks

                this.totalRubricWeightage =

                    response.data.total_rubric_weightage

                this.detailsLoading = false

                await this.loadEvaluations()

            }

            catch (error) {

                if (

                    !this.componentActive ||

                    requestId !== this.detailsRequestId

                ) {

                    return

                }

                if (!this.handleAuthError(error)) {

                    this.detailsError =

                        error.response?.data?.message ||

                        'Unable to retrieve examination details.'

                }

            }

            finally {

                if (requestId === this.detailsRequestId) {

                    this.detailsLoading = false

                }

            }

        },


        // ==================================================
        // Retrieve Student Evaluations
        // ==================================================

        async loadEvaluations() {

            if (

                !this.selectedExam ||

                !this.showDetailsModal ||

                this.evaluationsLoading

            ) {

                return

            }

            const requestId = ++this.evaluationRequestId

            const examId = this.selectedExam.id

            this.evaluationsLoading = true

            this.evaluationError = ''

            try {

                const response = await api.get(

                    `/admin/results/${examId}/evaluations`,

                    {

                        params: this.buildParams(

                            this.evaluationFilters

                        )

                    }

                )

                if (

                    !this.componentActive ||

                    requestId !== this.evaluationRequestId

                ) {

                    return

                }

                this.evaluations =

                    response.data.evaluations || []

                this.matchingEvaluations =

                    response.data.matching_evaluations ??

                    this.evaluations.length

            }

            catch (error) {

                if (

                    !this.componentActive ||

                    requestId !== this.evaluationRequestId

                ) {

                    return

                }

                this.evaluations = []

                this.matchingEvaluations = 0

                if (!this.handleAuthError(error)) {

                    this.evaluationError =

                        error.response?.data?.message ||

                        'Unable to retrieve student evaluations.'

                }

            }

            finally {

                if (requestId === this.evaluationRequestId) {

                    this.evaluationsLoading = false

                }

            }

        },


        // ==================================================
        // Close Examination Details
        // ==================================================

        closeDetails() {

            this.detailsRequestId++

            this.evaluationRequestId++

            this.showDetailsModal = false

            this.selectedExam = null

            this.detailsLoading = false

            this.evaluationsLoading = false

            this.detailsError = ''

            this.evaluationError = ''

        },


        // ==================================================
        // Open Publication Confirmation
        // ==================================================

        openPublishModal(exam) {

            if (this.publishing) {

                return

            }

            if (!exam.can_publish || exam.results_published) {

                this.errorMessage =

                    exam.publication_message ||

                    'This examination is not ready for publication.'

                return

            }

            this.publishExam = { ...exam }

            this.publicationConfirmed = false

            this.publishError = ''

            this.showPublishModal = true

            this.$nextTick(() => {

                this.$el.querySelector(

                    '[aria-labelledby="publishResultsTitle"]'

                )?.focus()

            })

        },


        publishFromDetails() {

            if (!this.selectedExam?.can_publish) {

                return

            }

            const exam = { ...this.selectedExam }

            this.closeDetails()

            this.openPublishModal(exam)

        },


        // ==================================================
        // Close Publication Modal
        // ==================================================

        closePublishModal() {

            if (this.publishing) {

                return

            }

            this.showPublishModal = false

            this.publishExam = null

            this.publicationConfirmed = false

            this.publishError = ''

        },


        // ==================================================
        // Publish Examination Results
        // ==================================================

        async publishResults() {

            if (

                this.publishing ||

                !this.publicationConfirmed ||

                !this.publishExam?.can_publish ||

                this.publishExam.results_published

            ) {

                return

            }

            const examId = this.publishExam.id

            this.publishing = true

            this.publishError = ''

            this.successMessage = ''

            this.errorMessage = ''

            try {

                const response = await api.patch(

                    `/admin/results/${examId}/publish`

                )

                if (!this.componentActive) {

                    return

                }

                this.publishing = false

                this.closePublishModal()

                this.successMessage =

                    `${response.data.message} ` +

                    `${response.data.published_results} result(s) published. ` +

                    `${response.data.notified_students} student(s) notified.`

                await this.loadPage()

            }

            catch (error) {

                if (!this.componentActive) {

                    return

                }

                if (!this.handleAuthError(error)) {

                    this.publishError =

                        error.response?.data?.message ||

                        'Unable to publish examination results.'

                    if (error.response?.status === 409) {

                        this.publishExam.can_publish = false

                        this.publicationConfirmed = false

                        await this.loadPage()

                    }

                }

            }

            finally {

                this.publishing = false

            }

        },


        // ==================================================
        // Progress Bar Width
        // ==================================================

        progressWidth(value) {

            const percentage = Number(value) || 0

            return `${Math.max(0, Math.min(percentage, 100))}%`

        },


        // ==================================================
        // Format Percentage
        // ==================================================

        formatPercentage(value) {

            if (value === null || value === undefined) {

                return '-'

            }

            const percentage = Number(value)

            if (!Number.isFinite(percentage)) {

                return '-'

            }

            return `${percentage.toFixed(2)}%`

        },


        // ==================================================
        // Format Date
        // ==================================================

        formatDate(value) {

            if (!value) {

                return '-'

            }

            const date = new Date(`${value}T00:00:00Z`)

            if (Number.isNaN(date.getTime())) {

                return '-'

            }

            return new Intl.DateTimeFormat(

                'en-IN',

                {

                    timeZone: 'UTC',

                    day: '2-digit',

                    month: 'short',

                    year: 'numeric'

                }

            ).format(date)

        },


        // ==================================================
        // Status Styling
        // ==================================================

        statusClass(status) {

            const classes = {

                Published: 'bg-success',

                'Ready to Publish': 'bg-primary',

                'Not Ready': 'bg-warning text-dark',

                Draft: 'bg-secondary',

                Booked: 'bg-primary',

                Completed: 'bg-success',

                Cancelled: 'bg-danger',

                Evaluated: 'bg-success',

                'Pending Evaluation': 'bg-warning text-dark',

                'Invalid Evaluation': 'bg-danger',

                'Awaiting Completion': 'bg-info text-dark',

                'Not Applicable': 'bg-secondary'

            }

            return classes[status] || 'bg-secondary'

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


<style scoped>

.summary-box {

    background-color: #f3f5f9;

    border: 1px solid #e5e7eb;

    border-radius: 8px;

    padding: 12px;

    height: 100%;

    overflow-wrap: anywhere;

}

.remarks-cell {

    min-width: 180px;

    max-width: 300px;

    white-space: pre-wrap;

    overflow-wrap: anywhere;

}

.modal-backdrop-custom {

    background-color: rgba(0, 0, 0, 0.5);

}

</style>
