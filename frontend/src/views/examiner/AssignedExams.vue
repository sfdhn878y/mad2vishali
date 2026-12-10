
<template>

    <div class="min-vh-100">

        <Navbar role="Examiner" />

        <div class="d-flex flex-column flex-md-row">

            <Sidebar role="Examiner" />

            <main class="gradex-content">

                <h2 class="gradex-page-title">
                    Assigned Examinations
                </h2>

                <p class="text-muted mb-4">
                    View your assigned examinations,
                    schedules and evaluation rubrics.
                </p>

                <!-- Error Message -->

                <div
                    v-if="errorMessage"
                    class="alert alert-danger"
                >
                    {{ errorMessage }}
                </div>

                <!-- Statistics -->

                <div class="row g-3 mb-4">

                    <div class="col-md-4">

                        <div class="card gradex-card p-4">

                            <p class="text-muted mb-2">
                                Assigned Examinations
                            </p>

                            <h3 class="text-primary mb-0">
                                {{ loading || loadFailed
                                    ? '—'
                                    : examinations.length }}
                            </h3>

                        </div>

                    </div>

                    <div class="col-md-4">

                        <div class="card gradex-card p-4">

                            <p class="text-muted mb-2">
                                Active Examinations
                            </p>

                            <h3 class="text-success mb-0">
                                {{ loading || loadFailed
                                    ? '—'
                                    : activeExaminations }}
                            </h3>

                        </div>

                    </div>

                    <div class="col-md-4">

                        <div class="card gradex-card p-4">

                            <p class="text-muted mb-2">
                                Completed Examinations
                            </p>

                            <h3 class="text-info mb-0">
                                {{ loading || loadFailed
                                    ? '—'
                                    : completedExaminations }}
                            </h3>

                        </div>

                    </div>

                </div>

                <!-- Search and Filter -->

                <div class="card gradex-card p-3 mb-4">

                    <div class="row g-3">

                        <div class="col-md-8">

                            <input
                                type="text"
                                class="form-control"
                                v-model="search"
                                placeholder="Search examination or course..."
                            >

                        </div>

                        <div class="col-md-4">

                            <select
                                class="form-select"
                                v-model="statusFilter"
                            >

                                <option value="All">
                                    All Status
                                </option>

                                <option value="Draft">
                                    Draft
                                </option>

                                <option value="Slot Creation">
                                    Slot Creation
                                </option>

                                <option value="Booking Open">
                                    Booking Open
                                </option>

                                <option value="Closed">
                                    Closed
                                </option>

                                <option value="Completed">
                                    Completed
                                </option>

                            </select>

                        </div>

                    </div>

                </div>

                <!-- Examination Details -->

                <div
                    v-if="selectedExam"
                    class="card gradex-card p-4 mb-4"
                >

                    <div class="d-flex justify-content-between
                                align-items-center mb-3">

                        <h5 class="mb-0">
                            Examination Details
                        </h5>

                        <button
                            class="btn btn-outline-secondary btn-sm"
                            @click="closeDetails"
                        >
                            Close
                        </button>

                    </div>

                    <h4 class="text-primary">
                        {{ selectedExam.exam_name }}
                    </h4>

                    <p class="text-muted">
                        {{ selectedExam.exam_description }}
                    </p>

                    <div class="row g-3">

                        <div class="col-md-6">

                            <strong>Course Code</strong>

                            <p>{{ selectedExam.course_code }}</p>

                        </div>

                        <div class="col-md-6">

                            <strong>Course Name</strong>

                            <p>{{ selectedExam.course_name }}</p>

                        </div>

                        <div class="col-md-6">

                            <strong>Examination Type</strong>

                            <p>{{ selectedExam.exam_type }}</p>

                        </div>

                        <div class="col-md-6">

                            <strong>Duration</strong>

                            <p>{{ selectedExam.duration }} minutes</p>

                        </div>

                        <div class="col-md-6">

                            <strong>Maximum Marks</strong>

                            <p>{{ selectedExam.max_marks }}</p>

                        </div>

                        <div class="col-md-6">

                            <strong>Status</strong>

                            <p>{{ selectedExam.status }}</p>

                        </div>

                    </div>

                    <hr>

                    <!-- Examination Timeline -->

                    <h5 class="mb-3">
                        Examination Timeline (IST)
                    </h5>

                    <div class="table-responsive">

                        <table class="table gradex-table">

                            <thead>

                                <tr>
                                    <th>Activity</th>
                                    <th>Start</th>
                                    <th>End</th>
                                </tr>

                            </thead>

                            <tbody>

                                <tr>

                                    <td>Slot Creation</td>

                                    <td>
                                        {{ formatDateTime(
                                            selectedExam.slot_create_start_date
                                        ) }}
                                    </td>

                                    <td>
                                        {{ formatDateTime(
                                            selectedExam.slot_create_end_date
                                        ) }}
                                    </td>

                                </tr>

                                <tr>

                                    <td>Student Booking</td>

                                    <td>
                                        {{ formatDateTime(
                                            selectedExam.booking_start_time
                                        ) }}
                                    </td>

                                    <td>
                                        {{ formatDateTime(
                                            selectedExam.booking_end_time
                                        ) }}
                                    </td>

                                </tr>

                                <tr>

                                    <td>Examination Period</td>

                                    <td>
                                        {{ formatDate(
                                            selectedExam.exam_start_date
                                        ) }}
                                    </td>

                                    <td>
                                        {{ formatDate(
                                            selectedExam.exam_end_date
                                        ) }}
                                    </td>

                                </tr>

                            </tbody>

                        </table>

                    </div>

                    <!-- Examination Controls -->

                    <h5 class="mt-3 mb-3">
                        Examination Controls
                    </h5>

                    <div class="row g-3">

                        <div class="col-md-4">

                            <strong>Slot Creation</strong>

                            <p>

                                <span
                                    class="badge"
                                    :class="selectedExam.slot_open
                                        ? 'bg-success'
                                        : 'bg-secondary'"
                                >

                                    {{ selectedExam.slot_open
                                        ? 'Enabled'
                                        : 'Disabled' }}

                                </span>

                            </p>

                        </div>

                        <div class="col-md-4">

                            <strong>Student Booking</strong>

                            <p>

                                <span
                                    class="badge"
                                    :class="selectedExam.booking_open
                                        ? 'bg-success'
                                        : 'bg-secondary'"
                                >

                                    {{ selectedExam.booking_open
                                        ? 'Enabled'
                                        : 'Disabled' }}

                                </span>

                            </p>

                        </div>

                        <div class="col-md-4">

                            <strong>Results</strong>

                            <p>

                                <span
                                    class="badge"
                                    :class="selectedExam.results_published
                                        ? 'bg-success'
                                        : 'bg-secondary'"
                                >

                                    {{ selectedExam.results_published
                                        ? 'Published'
                                        : 'Not Published' }}

                                </span>

                            </p>

                        </div>

                    </div>

                    <!-- Slot Statistics -->

                    <h5 class="mt-3 mb-3">
                        Slot and Booking Statistics
                    </h5>

                    <div class="row g-3">

                        <div
                            v-for="stat in detailStatistics"
                            :key="stat.title"
                            class="col-sm-6 col-lg-3"
                        >

                            <div class="border rounded p-3 h-100">

                                <p class="text-muted small mb-2">
                                    {{ stat.title }}
                                </p>

                                <h4 class="mb-0 text-primary">
                                    {{ stat.value }}
                                </h4>

                            </div>

                        </div>

                    </div>

                    <div
                        class="alert mt-4 mb-0"
                        :class="selectedExam.can_create_slots
                            ? 'alert-success'
                            : 'alert-warning'"
                    >

                        {{ selectedExam.slot_creation_message }}

                    </div>

                </div>

                <!-- Rubric Details -->

                <div
                    v-if="rubric"
                    class="card gradex-card p-4 mb-4"
                >

                    <div class="d-flex justify-content-between
                                align-items-center mb-3">

                        <h5 class="mb-0">
                            Evaluation Rubrics
                        </h5>

                        <button
                            class="btn btn-outline-secondary btn-sm"
                            @click="closeRubrics"
                        >
                            Close
                        </button>

                    </div>

                    <h5 class="text-primary">
                        {{ rubric.exam_name }}
                    </h5>

                    <p class="text-muted">
                        Rubrics are configured by the administrator.
                    </p>

                    <!-- Rubric Statistics -->

                    <div class="row g-3 mb-4">

                        <div class="col-md-3">

                            <div class="border rounded p-3">

                                <p class="text-muted small mb-2">
                                    Total Questions
                                </p>

                                <h4 class="mb-0">
                                    {{ rubric.total_questions }}
                                </h4>

                            </div>

                        </div>

                        <div class="col-md-3">

                            <div class="border rounded p-3">

                                <p class="text-muted small mb-2">
                                    Maximum Marks
                                </p>

                                <h4 class="mb-0">
                                    {{ rubric.max_marks }}
                                </h4>

                            </div>

                        </div>

                        <div class="col-md-3">

                            <div class="border rounded p-3">

                                <p class="text-muted small mb-2">
                                    Allocated Marks
                                </p>

                                <h4 class="mb-0">
                                    {{ rubric.total_marks }}
                                </h4>

                            </div>

                        </div>

                        <div class="col-md-3">

                            <div class="border rounded p-3">

                                <p class="text-muted small mb-2">
                                    Total Weightage
                                </p>

                                <h4 class="mb-0">
                                    {{ rubric.total_weightage }}%
                                </h4>

                            </div>

                        </div>

                    </div>

                    <div
                        class="alert"
                        :class="rubric.rubric_complete
                            ? 'alert-success'
                            : 'alert-warning'"
                    >

                        {{ rubric.rubric_complete
                            ? 'Evaluation rubric is complete.'
                            : 'Evaluation rubric is incomplete.' }}

                    </div>

                    <!-- Rubric Table -->

                    <div class="table-responsive">

                        <table class="table gradex-table table-hover">

                            <thead>

                                <tr>
                                    <th>S.No.</th>
                                    <th>Question</th>
                                    <th>Description</th>
                                    <th>Marks</th>
                                    <th>Weightage</th>
                                </tr>

                            </thead>

                            <tbody>

                                <tr
                                    v-for="(question, index) in rubric.questions"
                                    :key="question.id"
                                >

                                    <td>{{ index + 1 }}</td>

                                    <td>{{ question.question }}</td>

                                    <td>
                                        {{ question.description || '-' }}
                                    </td>

                                    <td>{{ question.marks }}</td>

                                    <td>{{ question.weightage }}%</td>

                                </tr>

                                <tr v-if="rubric.questions.length === 0">

                                    <td
                                        colspan="5"
                                        class="text-center text-muted py-3"
                                    >
                                        No rubric questions configured.
                                    </td>

                                </tr>

                            </tbody>

                            <tfoot>

                                <tr class="fw-bold">

                                    <td colspan="3">
                                        Total
                                    </td>

                                    <td>{{ rubric.total_marks }}</td>

                                    <td>{{ rubric.total_weightage }}%</td>

                                </tr>

                            </tfoot>

                        </table>

                    </div>

                </div>

                <!-- Loading -->

                <div
                    v-if="loading || loadingDetails"
                    class="alert alert-info"
                >
                    Loading examination information...
                </div>

                <!-- Loading Failure -->

                <div
                    v-if="loadFailed && !loading"
                    class="card gradex-card p-4 text-center"
                >

                    <p class="text-muted">
                        Unable to load assigned examinations.
                    </p>

                    <button
                        class="btn btn-gradex"
                        @click="loadExaminations"
                    >
                        Retry
                    </button>

                </div>

                <!-- Examination Cards -->

                <div
                    v-if="!loading && !loadFailed"
                    class="row g-4"
                >

                    <div
                        v-for="exam in filteredExaminations"
                        :key="exam.id"
                        class="col-lg-6"
                    >

                        <div class="card gradex-card p-4 h-100">

                            <!-- Card Heading -->

                            <div class="d-flex justify-content-between
                                        align-items-start gap-2">

                                <div>

                                    <h5 class="text-primary">

                                        {{ exam.exam_name }}

                                    </h5>

                                    <p class="text-muted small">

                                        {{ exam.course_code }} -
                                        {{ exam.course_name }}

                                    </p>

                                </div>

                                <span
                                    class="badge"
                                    :class="statusClass(exam.status)"
                                >

                                    {{ exam.status }}

                                </span>

                            </div>

                            <p class="text-muted">

                                {{ exam.exam_description }}

                            </p>

                            <!-- Basic Information -->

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

                                <div class="col-6">

                                    <small class="text-muted">
                                        Examination Period
                                    </small>

                                    <div class="fw-semibold small">

                                        {{ formatDate(exam.exam_start_date) }}

                                        to

                                        {{ formatDate(exam.exam_end_date) }}

                                    </div>

                                </div>

                            </div>

                            <hr>

                            <!-- Card Statistics -->

                            <div class="row text-center mb-3">

                                <div class="col-4">

                                    <small class="text-muted">
                                        Slots
                                    </small>

                                    <h4 class="text-primary">
                                        {{ exam.total_slots }}
                                    </h4>

                                </div>

                                <div class="col-4">

                                    <small class="text-muted">
                                        Bookings
                                    </small>

                                    <h4 class="text-success">
                                        {{ exam.total_bookings }}
                                    </h4>

                                </div>

                                <div class="col-4">

                                    <small class="text-muted">
                                        Pending Evaluations
                                    </small>

                                    <h4 class="text-danger">
                                        {{ exam.pending_evaluations }}
                                    </h4>

                                </div>

                            </div>

                            <!-- Rubric Status -->

                            <p class="small mb-2">

                                <strong>Rubric:</strong>

                                <span
                                    class="ms-2"
                                    :class="exam.rubric_complete
                                        ? 'text-success'
                                        : 'text-warning'"
                                >

                                    {{ exam.rubric_complete
                                        ? 'Complete'
                                        : 'Incomplete' }}

                                </span>

                            </p>

                            <!-- Slot Permission -->

                            <div
                                class="alert small py-2"
                                :class="exam.can_create_slots
                                    ? 'alert-success'
                                    : 'alert-warning'"
                            >

                                {{ exam.slot_creation_message }}

                            </div>

                            <!-- Action Buttons -->

                            <div class="d-flex flex-wrap gap-2 mt-auto">

                                <button
                                    class="btn btn-gradex btn-sm"
                                    @click="viewDetails(exam.id)"
                                    :disabled="loadingDetails"
                                >
                                    View Details
                                </button>

                                <button
                                    class="btn btn-outline-primary btn-sm"
                                    @click="viewRubrics(exam.id)"
                                    :disabled="loadingDetails"
                                >
                                    View Rubrics
                                </button>

                                <button
                                    class="btn btn-outline-success btn-sm"
                                    @click="manageSlots(exam.id)"
                                >
                                    Manage Slots
                                </button>

                                <button
                                    v-if="exam.status !== 'Draft' && exam.status !== 'Completed'"
                                    class="btn btn-outline-danger btn-sm"
                                    @click="completeExamination(exam.id)"
                                >
                                    Mark Completed
                                </button>

                            </div>

                        </div>

                    </div>

                    <!-- No Examinations -->

                    <div
                        v-if="filteredExaminations.length === 0"
                        class="col-12"
                    >

                        <div class="card gradex-card p-5 text-center">

                            <h5>No examinations found</h5>

                            <p class="text-muted mb-0">

                                {{ examinations.length === 0
                                    ? 'No examinations have been assigned to you.'
                                    : 'Try changing your search or filter.' }}

                            </p>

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

    name: 'AssignedExams',

    components: {
        Navbar,
        Sidebar
    },

    data() {

        return {

            examinations: [],

            search: '',

            statusFilter: 'All',

            loading: false,

            loadingDetails: false,

            loadFailed: false,

            errorMessage: '',

            selectedExam: null,

            rubric: null

        }

    },

    computed: {

        // Active Examinations

        activeExaminations() {

            return this.examinations.filter(

                exam => ['Slot Creation', 'Booking Open', 'Closed'].includes(exam.status)

            ).length

        },


        // Completed Examinations

        completedExaminations() {

            return this.examinations.filter(

                exam => exam.status === 'Completed'

            ).length

        },


        // Search and Filter

        filteredExaminations() {

            const keyword = this.search.trim().toLowerCase()

            return this.examinations.filter(exam => {

                const matchesSearch =

                    (exam.exam_name || '')
                        .toLowerCase().includes(keyword) ||

                    (exam.course_name || '')
                        .toLowerCase().includes(keyword) ||

                    (exam.course_code || '')
                        .toLowerCase().includes(keyword)

                const matchesStatus =

                    this.statusFilter === 'All' ||

                    exam.status === this.statusFilter

                return matchesSearch && matchesStatus

            })

        },


        // Detailed Statistics

        detailStatistics() {

            if (!this.selectedExam) {

                return []

            }

            return [

                {
                    title: 'Total Slots',
                    value: this.selectedExam.total_slots
                },

                {
                    title: 'Available Slots',
                    value: this.selectedExam.available_slots
                },

                {
                    title: 'Full Slots',
                    value: this.selectedExam.full_slots
                },

                {
                    title: 'Total Capacity',
                    value: this.selectedExam.total_capacity
                },

                {
                    title: 'Total Bookings',
                    value: this.selectedExam.total_bookings
                },

                {
                    title: 'Completed Bookings',
                    value: this.selectedExam.completed_bookings
                },

                {
                    title: 'Cancelled Bookings',
                    value: this.selectedExam.cancelled_bookings
                },

                {
                    title: 'Pending Evaluations',
                    value: this.selectedExam.pending_evaluations
                }

            ]

        }

    },

    mounted() {

        this.loadExaminations()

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


        // Retrieve Assigned Examinations

        async loadExaminations() {

            this.loading = true

            this.loadFailed = false

            this.errorMessage = ''

            try {

                const response = await api.get(

                    '/examiner/examinations'

                )

                this.examinations = response.data

            }

            catch (error) {

                this.loadFailed = true

                this.handleError(

                    error,

                    'Unable to load assigned examinations.'

                )

            }

            finally {

                this.loading = false

            }

        },


        // Mark Examination as Completed

        async completeExamination(examId) {

            if (!window.confirm('Mark this examination as completed?')) {

                return

            }

            try {

                await api.patch(`/examiner/examinations/${examId}/complete`)

                await this.loadExaminations()

            }

            catch (error) {

                this.handleError(error, 'Unable to complete the examination.')

            }

        },


        // View Individual Examination Details

        async viewDetails(examId) {

            if (this.loadingDetails) {

                return

            }

            this.loadingDetails = true

            this.errorMessage = ''

            this.selectedExam = null

            this.rubric = null

            try {

                const response = await api.get(

                    `/examiner/examinations/${examId}`

                )

                this.selectedExam = response.data

                window.scrollTo({

                    top: 0,

                    behavior: 'smooth'

                })

            }

            catch (error) {

                this.handleError(

                    error,

                    'Unable to retrieve examination details.'

                )

            }

            finally {

                this.loadingDetails = false

            }

        },


        // Retrieve Evaluation Rubrics

        async viewRubrics(examId) {

            if (this.loadingDetails) {

                return

            }

            this.loadingDetails = true

            this.errorMessage = ''

            this.selectedExam = null

            this.rubric = null

            try {

                const response = await api.get(

                    `/examiner/examinations/${examId}/rubrics`

                )

                this.rubric = response.data

                window.scrollTo({

                    top: 0,

                    behavior: 'smooth'

                })

            }

            catch (error) {

                this.handleError(

                    error,

                    'Unable to retrieve evaluation rubrics.'

                )

            }

            finally {

                this.loadingDetails = false

            }

        },


        // Close Examination Details

        closeDetails() {

            this.selectedExam = null

        },


        // Close Rubric Details

        closeRubrics() {

            this.rubric = null

        },


        // Navigate to Slot Management

        manageSlots(examId) {

            const route = this.$router.resolve({

                path: '/examiner/slots',

                query: {

                    exam_id: examId

                }

            })

            if (route.matched.length === 0) {

                window.alert(

                    'Slot Management will be available in the next milestone.'

                )

                return

            }

            this.$router.push({

                path: '/examiner/slots',

                query: {

                    exam_id: examId

                }

            })

        },


        // Examination Status Colour

        statusClass(status) {

            if (status === 'Slot Creation' || status === 'Booking Open') {

                return 'bg-success'

            }

            if (status === 'Completed') {

                return 'bg-primary'

            }

            return 'bg-secondary'

        },


        // Format Date

        formatDate(value) {

            if (!value) {

                return '-'

            }

            const [year, month, day] = value.split('-')

            return `${day}/${month}/${year}`

        },


        // Format Date and Time

        formatDateTime(value) {

            if (!value) {

                return '-'

            }

            const [date, time] = value.split('T')

            return `${this.formatDate(date)} ${time
                ? time.substring(0, 5)
                : ''}`

        }

    }

}

</script>
