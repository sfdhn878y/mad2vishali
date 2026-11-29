
<template>

    <div class="min-vh-100">

        <Navbar role="Examiner" />

        <div class="d-flex flex-column flex-md-row">

            <Sidebar role="Examiner" />

            <main class="gradex-content">

                <h2 class="gradex-page-title">
                    Evaluation Management
                </h2>

                <p class="text-muted mb-4">
                    Evaluate student performance using examination rubrics.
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

                <!-- Evaluation Statistics -->

                <div class="row g-3 mb-4">

                    <div
                        v-for="stat in statistics"
                        :key="stat.title"
                        class="col-md-4"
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

                        <div class="col-md-6">

                            <label class="form-label">
                                Search Student
                            </label>

                            <input
                                type="text"
                                class="form-control"
                                v-model="search"
                                placeholder="Search student or examination..."
                            >

                        </div>

                        <div class="col-md-3">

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

                        <div class="col-md-3">

                            <label class="form-label">
                                Evaluation Status
                            </label>

                            <select
                                class="form-select"
                                v-model="statusFilter"
                            >

                                <option value="All">
                                    All Status
                                </option>

                                <option value="Pending">
                                    Pending
                                </option>

                                <option value="Evaluated">
                                    Evaluated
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
                                @click="refreshEvaluations"
                                :disabled="loading || loadingDetails || saving"
                            >
                                Refresh
                            </button>

                        </div>

                    </div>

                </div>

                <!-- Evaluation Form -->

                <div
                    v-if="evaluationData"
                    class="card gradex-card p-4 mb-4"
                >

                    <div class="d-flex justify-content-between
                                align-items-center mb-4">

                        <h5 class="mb-0">

                            {{ evaluationData.evaluation

                                ? 'Student Evaluation Details'

                                : 'Evaluate Student' }}

                        </h5>

                        <button
                            class="btn btn-outline-secondary btn-sm"
                            @click="closeEvaluation"
                            :disabled="saving"
                        >
                            Close
                        </button>

                    </div>

                    <!-- Student Information -->

                    <h6 class="text-primary mb-3">
                        Student and Examination Information
                    </h6>

                    <div class="row g-3 mb-3">

                        <div class="col-md-6">

                            <small class="text-muted">
                                Student Name
                            </small>

                            <p class="fw-semibold">
                                {{ evaluationData.booking.student_name }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Student ID
                            </small>

                            <p>
                                {{ evaluationData.booking.student_id }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Email
                            </small>

                            <p>
                                {{ evaluationData.booking.student_email }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Examination
                            </small>

                            <p>
                                {{ evaluationData.exam_name }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Course
                            </small>

                            <p>
                                {{ evaluationData.booking.course_name }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Examination Date
                            </small>

                            <p>
                                {{ formatDate(
                                    evaluationData.booking.slot_date
                                ) }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Maximum Marks
                            </small>

                            <p class="fw-semibold">
                                {{ evaluationData.max_marks }}
                            </p>

                        </div>

                        <div class="col-md-6">

                            <small class="text-muted">
                                Evaluation Status
                            </small>

                            <p>

                                <span
                                    class="badge"
                                    :class="statusClass(
                                        evaluationData.booking.evaluation_status
                                    )"
                                >
                                    {{ evaluationData.booking.evaluation_status }}
                                </span>

                            </p>

                        </div>

                    </div>

                    <!-- Permission Information -->

                    <div
                        class="alert"
                        :class="canModify
                            ? 'alert-success'
                            : 'alert-warning'"
                    >
                        {{ permissionMessage }}
                    </div>

                    <hr>

                    <!-- Rubric Evaluation Form -->

                    <form @submit.prevent="saveEvaluation">

                        <h5 class="mb-3">
                            Examination Rubric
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
                                            in evaluationData.questions"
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

                                        <td style="min-width: 120px">

                                            <input
                                                type="number"
                                                class="form-control"
                                                v-model.number="
                                                    awardedMarks[question.question_id]
                                                "
                                                min="0"
                                                :max="question.max_marks"
                                                step="1"
                                                placeholder="Marks"
                                                :disabled="!canModify || saving"
                                                required
                                            >

                                        </td>

                                    </tr>

                                    <tr
                                        v-if="evaluationData.questions.length === 0"
                                    >

                                        <td
                                            colspan="5"
                                            class="text-center text-muted py-4"
                                        >
                                            No rubric questions available.
                                        </td>

                                    </tr>

                                </tbody>

                            </table>

                        </div>

                        <!-- Marks Summary -->

                        <div class="row g-3 mb-4">

                            <div class="col-md-4">

                                <div class="border rounded p-3">

                                    <small class="text-muted">
                                        Questions Evaluated
                                    </small>

                                    <h4 class="mt-2 mb-0">

                                        {{ answeredQuestions }} /
                                        {{ evaluationData.total_questions }}

                                    </h4>

                                </div>

                            </div>

                            <div class="col-md-4">

                                <div class="border rounded p-3">

                                    <small class="text-muted">
                                        Total Marks
                                    </small>

                                    <h4 class="text-success mt-2 mb-0">

                                        {{ totalMarks }} /
                                        {{ evaluationData.max_marks }}

                                    </h4>

                                </div>

                            </div>

                            <div class="col-md-4">

                                <div class="border rounded p-3">

                                    <small class="text-muted">
                                        Percentage
                                    </small>

                                    <h4 class="text-primary mt-2 mb-0">

                                        {{ percentage }}%

                                    </h4>

                                </div>

                            </div>

                        </div>

                        <!-- Marks Progress Bar -->

                        <div class="progress mb-4">

                            <div
                                class="progress-bar bg-success"
                                :style="{
                                    width: Math.min(
                                        100,
                                        Math.max(0, percentage)
                                    ) + '%'
                                }"
                            >
                                {{ percentage }}%
                            </div>

                        </div>

                        <!-- Examiner Remarks -->

                        <div class="mb-4">

                            <label class="form-label fw-semibold">
                                Examiner Remarks
                            </label>

                            <textarea
                                class="form-control"
                                rows="4"
                                v-model="remarks"
                                maxlength="2000"
                                placeholder="Enter feedback about student performance..."
                                :disabled="!canModify || saving"
                            ></textarea>

                            <small class="text-muted">

                                {{ remarks.length }} / 2000 characters

                            </small>

                        </div>

                        <!-- Existing Evaluation Information -->

                        <div
                            v-if="evaluationData.evaluation"
                            class="border rounded p-3 mb-4"
                        >

                            <h6>Submitted Evaluation</h6>

                            <p class="mb-1">

                                Evaluated By:

                                {{ evaluationData.evaluation.examiner_name }}

                            </p>

                            <p class="mb-1">

                                Last Saved (IST):

                                {{ formatTimestamp(
                                    evaluationData.evaluation.evaluation_date
                                ) }}

                            </p>

                            <p class="mb-0">

                                Results:

                                {{ evaluationData.results_published

                                    ? 'Published'

                                    : 'Not Published' }}

                            </p>

                        </div>

                        <!-- Form Actions -->

                        <div class="d-flex flex-wrap gap-2">

                            <button
                                v-if="canModify"
                                type="submit"
                                class="btn btn-gradex"
                                :disabled="saving || !allMarksValid"
                            >

                                {{ saving

                                    ? 'Saving...'

                                    : evaluationData.evaluation

                                        ? 'Update Evaluation'

                                        : 'Submit Evaluation' }}

                            </button>

                            <button
                                type="button"
                                class="btn btn-outline-secondary"
                                @click="closeEvaluation"
                                :disabled="saving"
                            >
                                Close
                            </button>

                        </div>

                    </form>

                </div>

                <!-- Loading State -->

                <div
                    v-if="loading || loadingDetails"
                    class="alert alert-info"
                >
                    Loading evaluation information...
                </div>

                <!-- Loading Failure -->

                <div
                    v-if="loadFailed && !loading"
                    class="card gradex-card p-4 text-center"
                >

                    <p class="text-muted">
                        Unable to retrieve evaluations.
                    </p>

                    <button
                        class="btn btn-gradex"
                        @click="refreshEvaluations"
                    >
                        Retry
                    </button>

                </div>

                <!-- Evaluation List -->

                <div
                    v-if="!loading && !loadFailed"
                    class="card gradex-card p-4"
                >

                    <div class="d-flex justify-content-between
                                align-items-center mb-3">

                        <h5 class="mb-0">
                            Student Evaluations
                        </h5>

                        <small class="text-muted">

                            Showing {{ filteredEvaluations.length }}
                            of {{ evaluations.length }}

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

                                    <th>Marks</th>

                                    <th>Evaluation Status</th>

                                    <th>Results</th>

                                    <th>Actions</th>

                                </tr>

                            </thead>

                            <tbody>

                                <tr
                                    v-for="(booking, index)
                                        in filteredEvaluations"
                                    :key="booking.id"
                                >

                                    <td>
                                        {{ index + 1 }}
                                    </td>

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
                                        {{ formatDate(booking.slot_date) }}
                                    </td>

                                    <td>

                                        {{ booking.total_marks !== null

                                            ? `${booking.total_marks} / ${booking.max_marks}`

                                            : '-' }}

                                    </td>

                                    <td>

                                        <span
                                            class="badge"
                                            :class="statusClass(
                                                booking.evaluation_status
                                            )"
                                        >
                                            {{ booking.evaluation_status }}
                                        </span>

                                    </td>

                                    <td>

                                        <span
                                            :class="booking.results_published
                                                ? 'text-success'
                                                : 'text-muted'"
                                        >

                                            {{ booking.results_published

                                                ? 'Published'

                                                : 'Not Published' }}

                                        </span>

                                    </td>

                                    <td>

                                        <button
                                            class="btn btn-outline-primary btn-sm"
                                            @click="openEvaluation(booking.id)"
                                            :disabled="loadingDetails || saving"
                                        >

                                            {{ booking.evaluation_status === 'Pending'
                                                && booking.can_evaluate

                                                ? 'Evaluate'

                                                : 'View' }}

                                        </button>

                                    </td>

                                </tr>

                                <!-- Empty Table -->

                                <tr v-if="filteredEvaluations.length === 0">

                                    <td
                                        colspan="8"
                                        class="text-center text-muted py-5"
                                    >

                                        <h6>

                                            {{ evaluations.length === 0

                                                ? 'No evaluations available'

                                                : 'No matching evaluations' }}

                                        </h6>

                                        <p class="mb-0">

                                            {{ evaluations.length === 0

                                                ? 'Completed student examinations will appear here.'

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

    name: 'Evaluation',

    components: {
        Navbar,
        Sidebar
    },

    data() {

        return {

            evaluations: [],

            evaluationData: null,

            awardedMarks: {},

            remarks: '',

            search: '',

            examFilter: 'All',

            statusFilter: 'All',

            loading: false,

            loadingDetails: false,

            loadFailed: false,

            saving: false,

            successMessage: '',

            errorMessage: ''

        }

    },

    computed: {

        // Evaluation Statistics

        statistics() {

            return [

                {
                    title: 'Total Evaluations',
                    value: this.evaluations.length,
                    color: 'text-primary'
                },

                {
                    title: 'Pending Evaluations',
                    value: this.evaluations.filter(
                        booking => booking.evaluation_status === 'Pending'
                    ).length,
                    color: 'text-warning'
                },

                {
                    title: 'Evaluated Students',
                    value: this.evaluations.filter(
                        booking => booking.evaluation_status === 'Evaluated'
                    ).length,
                    color: 'text-success'
                }

            ]

        },


        // Unique Examination Options

        examinationOptions() {

            const examinations = new Map()

            this.evaluations.forEach(booking => {

                examinations.set(

                    booking.exam_id,

                    {
                        id: booking.exam_id,
                        name: booking.exam_name
                    }

                )

            })

            return Array.from(examinations.values())

        },


        // Search and Filter Evaluations

        filteredEvaluations() {

            const keyword = this.search.trim().toLowerCase()

            return this.evaluations.filter(booking => {

                const matchesSearch =

                    (booking.student_name || '')
                        .toLowerCase().includes(keyword) ||

                    (booking.student_email || '')
                        .toLowerCase().includes(keyword) ||

                    (booking.exam_name || '')
                        .toLowerCase().includes(keyword) ||

                    String(booking.student_id)
                        .includes(keyword)

                const matchesExam =

                    this.examFilter === 'All' ||

                    booking.exam_id === this.examFilter

                const matchesStatus =

                    this.statusFilter === 'All' ||

                    booking.evaluation_status === this.statusFilter

                return (

                    matchesSearch &&

                    matchesExam &&

                    matchesStatus

                )

            })

        },


        // Check Evaluation Modification Permission

        canModify() {

            if (!this.evaluationData?.can_evaluate) {

                return false

            }

            const evaluation = this.evaluationData.evaluation

            if (

                evaluation &&

                evaluation.examiner_id !==
                    this.evaluationData.booking.examiner_id

            ) {

                return false

            }

            return true

        },


        permissionMessage() {

            if (!this.evaluationData) {

                return ''

            }

            if (

                this.evaluationData.evaluation &&

                this.evaluationData.evaluation.examiner_id !==
                    this.evaluationData.booking.examiner_id

            ) {

                return 'Evaluation belongs to another examiner.'

            }

            return this.evaluationData.evaluation_message

        },


        // Count Validly Evaluated Questions

        answeredQuestions() {

            if (!this.evaluationData) {

                return 0

            }

            return this.evaluationData.questions.filter(

                question => {

                    const marks =
                        this.awardedMarks[question.question_id]

                    return (

                        Number.isInteger(marks) &&

                        marks >= 0 &&

                        marks <= question.max_marks

                    )

                }

            ).length

        },


        // Automatically Calculate Total Marks

        totalMarks() {

            if (!this.evaluationData) {

                return 0

            }

            return this.evaluationData.questions.reduce(

                (total, question) => {

                    const marks =
                        this.awardedMarks[question.question_id]

                    if (

                        Number.isInteger(marks) &&

                        marks >= 0 &&

                        marks <= question.max_marks

                    ) {

                        return total + marks

                    }

                    return total

                },

                0

            )

        },


        // Calculate Percentage

        percentage() {

            if (!this.evaluationData?.max_marks) {

                return 0

            }

            return Number(

                (

                    this.totalMarks /

                    this.evaluationData.max_marks *

                    100

                ).toFixed(2)

            )

        },


        // Validate All Marks

        allMarksValid() {

            if (!this.evaluationData) {

                return false

            }

            return (

                this.evaluationData.questions.length > 0 &&

                this.answeredQuestions ===
                    this.evaluationData.questions.length &&

                this.totalMarks <=
                    this.evaluationData.max_marks &&

                this.remarks.length <= 2000

            )

        }

    },

    async mounted() {

        await this.loadEvaluations()

        // Navigation from Booked Students

        const bookingId = Number(

            this.$route.query.booking_id

        )

        if (

            Number.isInteger(bookingId) &&

            bookingId > 0 &&

            this.evaluations.some(

                booking => booking.id === bookingId

            )

        ) {

            await this.openEvaluation(bookingId)

        }

    },

    methods: {

        // Handle API Errors

        handleError(error, defaultMessage) {

            const status = error.response?.status

            if (status === 401 || status === 422) {

                sessionStorage.removeItem('token')

                sessionStorage.removeItem('role')

                this.$router.push('/')

                return

            }

            this.errorMessage =

                error.response?.data?.message ||

                defaultMessage

        },


        // Retrieve Evaluation List

        async loadEvaluations() {

            if (this.loading) {

                return

            }

            this.loading = true

            this.loadFailed = false

            this.errorMessage = ''

            try {

                const response = await api.get(

                    '/examiner/evaluations'

                )

                this.evaluations = response.data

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

                this.evaluations = []

                this.handleError(

                    error,

                    'Unable to retrieve evaluations.'

                )

            }

            finally {

                this.loading = false

            }

        },


        // Retrieve Individual Evaluation Form

        async openEvaluation(bookingId) {

            if (this.loadingDetails || this.saving) {

                return

            }

            if (

                this.evaluationData &&

                !window.confirm(
                    'Close the current evaluation? Unsaved changes will be lost.'
                )

            ) {

                return

            }

            this.loadingDetails = true

            this.errorMessage = ''

            this.successMessage = ''

            this.evaluationData = null

            this.awardedMarks = {}

            this.remarks = ''

            try {

                const response = await api.get(

                    `/examiner/evaluations/${bookingId}`

                )

                this.evaluationData = response.data

                const marks = {}

                this.evaluationData.questions.forEach(question => {

                    marks[question.question_id] =

                        question.awarded_marks ?? ''

                })

                this.awardedMarks = marks

                this.remarks =

                    this.evaluationData.evaluation?.remarks || ''

                window.scrollTo({

                    top: 0,

                    behavior: 'smooth'

                })

            }

            catch (error) {

                this.handleError(

                    error,

                    'Unable to retrieve evaluation details.'

                )

            }

            finally {

                this.loadingDetails = false

            }

        },


        // Submit or Update Evaluation

        async saveEvaluation() {

            if (

                this.saving ||

                !this.evaluationData ||

                !this.canModify

            ) {

                return

            }

            this.errorMessage = ''

            this.successMessage = ''

            if (!this.allMarksValid) {

                this.errorMessage =

                    'Enter valid marks for every rubric question.'

                return

            }

            const confirmed = window.confirm(

                `Save evaluation with ${this.totalMarks} / ` +

                `${this.evaluationData.max_marks} marks?`

            )

            if (!confirmed) {

                return

            }

            const bookingId = this.evaluationData.booking.id

            const payload = {

                marks: this.evaluationData.questions.map(question => ({

                    question_id: question.question_id,

                    marks: this.awardedMarks[question.question_id]

                })),

                remarks: this.remarks.trim()

            }

            this.saving = true

            try {

                let response

                if (this.evaluationData.evaluation) {

                    response = await api.put(

                        `/examiner/evaluations/${bookingId}`,

                        payload

                    )

                }

                else {

                    response = await api.post(

                        `/examiner/evaluations/${bookingId}`,

                        payload

                    )

                }

                this.successMessage = response.data.message

                this.resetEvaluationForm()

                await this.loadEvaluations()

            }

            catch (error) {

                this.handleError(

                    error,

                    'Unable to save student evaluation.'

                )

            }

            finally {

                this.saving = false

            }

        },


        // Reset Evaluation Form

        resetEvaluationForm() {

            this.evaluationData = null

            this.awardedMarks = {}

            this.remarks = ''

        },


        // Close Evaluation Form

        closeEvaluation() {

            if (this.saving) {

                return

            }

            if (

                this.canModify &&

                !window.confirm(
                    'Close this evaluation? Unsaved changes will be lost.'
                )

            ) {

                return

            }

            this.resetEvaluationForm()

        },


        // Refresh Evaluation List

        async refreshEvaluations() {

            if (this.evaluationData) {

                const confirmed = window.confirm(

                    'Refresh evaluations? Unsaved changes will be lost.'

                )

                if (!confirmed) {

                    return

                }

                this.resetEvaluationForm()

            }

            await this.loadEvaluations()

        },


        // Reset Filters

        resetFilters() {

            this.search = ''

            this.examFilter = 'All'

            this.statusFilter = 'All'

        },


        // Evaluation Status Colour

        statusClass(status) {

            if (status === 'Evaluated') {

                return 'bg-success'

            }

            if (status === 'Pending') {

                return 'bg-warning text-dark'

            }

            return 'bg-secondary'

        },


        // Format Examination Date

        formatDate(value) {

            if (!value) {

                return '-'

            }

            const [year, month, day] = value.split('-')

            return `${day}/${month}/${year}`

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
