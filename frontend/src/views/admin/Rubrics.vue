
<template>

    <div class="min-vh-100">

        <Navbar role="Admin" />

        <div class="d-flex flex-column flex-md-row">

            <Sidebar role="Admin" />

            <main class="gradex-content">

                <h2 class="gradex-page-title">
                    Rubric Management
                </h2>

                <p class="text-muted mb-4">
                    Define examination questions and evaluation criteria.
                </p>

                <!-- Success Message -->

                <div v-if="successMessage"
                     class="alert alert-success">

                    {{ successMessage }}

                </div>

                <!-- Error Message -->

                <div v-if="errorMessage"
                     class="alert alert-danger">

                    {{ errorMessage }}

                </div>

                <!-- Examination Selection -->

                <div class="card gradex-card p-4 mb-4">

                    <label class="form-label fw-semibold">
                        Select Examination
                    </label>

                    <select
                        class="form-select"
                        v-model="selectedExamId"
                        @change="changeExamination"
                        :disabled="loadingExams || loading || saving"
                    >

                        <option value="">
                            Select an examination
                        </option>

                        <option
                            v-for="exam in examinations"
                            :key="exam.id"
                            :value="exam.id"
                        >

                            {{ exam.exam_name }} -
                            {{ exam.course_name }}

                        </option>

                    </select>

                    <p
                        v-if="loadingExams"
                        class="text-muted small mt-2 mb-0"
                    >
                        Loading examinations...
                    </p>

                    <p
                        v-else-if="examinations.length === 0"
                        class="text-muted small mt-2 mb-0"
                    >
                        No examinations available.
                        Create an examination first.
                    </p>

                </div>

                <!-- Loading Rubric -->

                <div
                    v-if="loading"
                    class="card gradex-card p-4 text-center"
                >
                    Loading rubric details...
                </div>

                <!-- No Examination Selected -->

                <div
                    v-else-if="!selectedExamId"
                    class="card gradex-card p-5 text-center text-muted"
                >
                    Select an examination to manage its rubric.
                </div>

                <!-- Rubric Details -->

                <div v-else-if="rubric">

                    <h5 class="mb-3">

                        {{ rubric.exam_name }}

                    </h5>

                    <!-- Summary Cards -->

                    <div class="row g-3 mb-4">

                        <div class="col-sm-6 col-xl-3">

                            <div class="card gradex-card p-3 h-100">

                                <p class="text-muted mb-2">
                                    Maximum Marks
                                </p>

                                <h3 class="text-primary mb-0">

                                    {{ rubric.max_marks }}

                                </h3>

                            </div>

                        </div>

                        <div class="col-sm-6 col-xl-3">

                            <div class="card gradex-card p-3 h-100">

                                <p class="text-muted mb-2">
                                    Allocated Marks
                                </p>

                                <h3 class="text-success mb-0">

                                    {{ rubric.total_marks }}

                                </h3>

                            </div>

                        </div>

                        <div class="col-sm-6 col-xl-3">

                            <div class="card gradex-card p-3 h-100">

                                <p class="text-muted mb-2">
                                    Remaining Marks
                                </p>

                                <h3 class="text-warning mb-0">

                                    {{ rubric.remaining_marks }}

                                </h3>

                            </div>

                        </div>

                        <div class="col-sm-6 col-xl-3">

                            <div class="card gradex-card p-3 h-100">

                                <p class="text-muted mb-2">
                                    Total Weightage
                                </p>

                                <h3 class="text-info mb-0">

                                    {{ rubric.total_weightage }}%

                                </h3>

                            </div>

                        </div>

                    </div>

                    <!-- Rubric Completion -->

                    <div class="card gradex-card p-4 mb-4">

                        <h5 class="mb-3">
                            Rubric Completion
                        </h5>

                        <!-- Marks Progress -->

                        <div class="d-flex justify-content-between mb-2">

                            <span>Marks Allocation</span>

                            <span>

                                {{ rubric.total_marks }} /
                                {{ rubric.max_marks }}

                            </span>

                        </div>

                        <div class="progress mb-4">

                            <div
                                class="progress-bar bg-primary"
                                role="progressbar"
                                :style="{ width: marksPercentage + '%' }"
                                :aria-valuenow="marksPercentage"
                                aria-valuemin="0"
                                aria-valuemax="100"
                            >

                                {{ marksPercentage }}%

                            </div>

                        </div>

                        <!-- Weightage Progress -->

                        <div class="d-flex justify-content-between mb-2">

                            <span>Weightage Allocation</span>

                            <span>

                                {{ rubric.total_weightage }} / 100%

                            </span>

                        </div>

                        <div class="progress mb-3">

                            <div
                                class="progress-bar bg-success"
                                role="progressbar"
                                :style="{ width: weightagePercentage + '%' }"
                                :aria-valuenow="weightagePercentage"
                                aria-valuemin="0"
                                aria-valuemax="100"
                            >

                                {{ weightagePercentage }}%

                            </div>

                        </div>

                        <!-- Completion Message -->

                        <div
                            v-if="rubric.rubric_complete"
                            class="alert alert-success mb-0"
                        >
                            Rubric completed successfully.
                            All marks and weightage have been allocated.
                        </div>

                        <div
                            v-else
                            class="alert alert-warning mb-0"
                        >

                            Rubric incomplete.

                            Remaining marks:
                            {{ rubric.remaining_marks }}.

                            Remaining weightage:
                            {{ rubric.remaining_weightage }}%.

                        </div>

                    </div>

                    <!-- Rubric Modification Restriction -->

                    <div
                        v-if="!rubric.can_modify"
                        class="alert alert-info"
                    >

                        {{ rubric.modification_message }}

                    </div>

                    <!-- Search and Add Question -->

                    <div class="d-flex flex-wrap
                                justify-content-between
                                gap-3 mb-4">

                        <input
                            type="text"
                            class="form-control w-auto"
                            v-model="search"
                            placeholder="Search questions..."
                        >

                        <button
                            class="btn btn-gradex"
                            @click="openAddForm"
                            :disabled="saving ||
                                !rubric.can_modify ||
                                rubric.remaining_marks <= 0"
                        >
                            + Add Question
                        </button>

                    </div>

                    <!-- Add / Edit Question Form -->

                    <div
                        v-if="showForm && rubric.can_modify"
                        class="card gradex-card p-4 mb-4"
                    >

                        <h5 class="mb-3">

                            {{ isEditing
                                ? 'Edit Rubric Question'
                                : 'Add Rubric Question' }}

                        </h5>

                        <form @submit.prevent="saveQuestion">

                            <div class="row g-3">

                                <!-- Question -->

                                <div class="col-12">

                                    <label class="form-label">
                                        Question / Assessment Criteria
                                    </label>

                                    <textarea
                                        class="form-control"
                                        v-model.trim="form.question"
                                        rows="2"
                                        required
                                    ></textarea>

                                </div>

                                <!-- Description -->

                                <div class="col-12">

                                    <label class="form-label">
                                        Description
                                    </label>

                                    <textarea
                                        class="form-control"
                                        v-model.trim="form.description"
                                        rows="3"
                                        placeholder="Enter evaluation guidelines"
                                    ></textarea>

                                </div>

                                <!-- Marks -->

                                <div class="col-md-6">

                                    <label class="form-label">
                                        Maximum Marks
                                    </label>

                                    <input
                                        type="number"
                                        class="form-control"
                                        v-model.number="form.marks"
                                        min="1"
                                        :max="availableMarks"
                                        step="1"
                                        required
                                    >

                                    <small class="text-muted">

                                        Available marks:
                                        {{ availableMarks }}

                                    </small>

                                </div>

                                <!-- Weightage -->

                                <div class="col-md-6">

                                    <label class="form-label">
                                        Weightage (%)
                                    </label>

                                    <input
                                        type="number"
                                        class="form-control"
                                        v-model.number="form.weightage"
                                        min="0"
                                        :max="availableWeightage"
                                        step="1"
                                        required
                                    >

                                    <small class="text-muted">

                                        Available weightage:
                                        {{ availableWeightage }}%

                                    </small>

                                </div>

                            </div>

                            <!-- Form Buttons -->

                            <div class="d-flex gap-2 mt-4">

                                <button
                                    type="submit"
                                    class="btn btn-gradex"
                                    :disabled="saving"
                                >

                                    {{ saving
                                        ? 'Saving...'
                                        : isEditing
                                            ? 'Update Question'
                                            : 'Save Question' }}

                                </button>

                                <button
                                    type="button"
                                    class="btn btn-secondary"
                                    @click="closeForm"
                                    :disabled="saving"
                                >
                                    Cancel
                                </button>

                            </div>

                        </form>

                    </div>

                    <!-- Rubric Questions Table -->

                    <div class="card gradex-card p-4">

                        <h5 class="mb-3">

                            Rubric Questions
                            ({{ filteredQuestions.length }})

                        </h5>

                        <div class="table-responsive">

                            <table class="table gradex-table table-hover">

                                <thead>

                                    <tr>
                                        <th>S.No</th>
                                        <th>Question</th>
                                        <th>Description</th>
                                        <th>Marks</th>
                                        <th>Weightage</th>
                                        <th>Actions</th>
                                    </tr>

                                </thead>

                                <tbody>

                                    <tr
                                        v-for="(question, index) in filteredQuestions"
                                        :key="question.id"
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

                                            {{ question.marks }}

                                        </td>

                                        <td>

                                            {{ question.weightage }}%

                                        </td>

                                        <td>

                                            <div class="d-flex flex-wrap gap-2">

                                                <button
                                                    class="btn btn-outline-primary btn-sm"
                                                    @click="editQuestion(question)"
                                                    :disabled="saving || !rubric.can_modify"
                                                >
                                                    Edit
                                                </button>

                                                <button
                                                    class="btn btn-outline-danger btn-sm"
                                                    @click="deleteQuestion(question)"
                                                    :disabled="saving || !rubric.can_modify"
                                                >
                                                    Delete
                                                </button>

                                            </div>

                                        </td>

                                    </tr>

                                    <!-- Empty Table -->

                                    <tr v-if="filteredQuestions.length === 0">

                                        <td
                                            colspan="6"
                                            class="text-center text-muted py-4"
                                        >
                                            No rubric questions found.
                                        </td>

                                    </tr>

                                </tbody>

                                <!-- Total Marks -->

                                <tfoot v-if="rubric.questions.length > 0">

                                    <tr class="table-light fw-bold">

                                        <td colspan="3">
                                            Overall Total
                                        </td>

                                        <td>

                                            {{ rubric.total_marks }}

                                        </td>

                                        <td>

                                            {{ rubric.total_weightage }}%

                                        </td>

                                        <td></td>

                                    </tr>

                                </tfoot>

                            </table>

                        </div>

                    </div>

                </div>

                <!-- Failed Rubric Request -->

                <div
                    v-else
                    class="card gradex-card p-4 text-center"
                >

                    <p class="text-muted">
                        Rubric details unavailable.
                    </p>

                    <button
                        class="btn btn-gradex mx-auto"
                        @click="loadRubrics"
                    >
                        Retry
                    </button>

                </div>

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

    name: 'AdminRubrics',

    components: {
        Navbar,
        Sidebar
    },

    data() {

        return {

            examinations: [],

            selectedExamId: '',

            rubric: null,

            search: '',

            loadingExams: false,

            loading: false,

            saving: false,

            showForm: false,

            isEditing: false,

            editingId: null,

            originalMarks: 0,

            originalWeightage: 0,

            successMessage: '',

            errorMessage: '',

            form: {
                question: '',
                description: '',
                marks: 1,
                weightage: 0
            }

        }

    },

    computed: {

        // Filter Rubric Questions

        filteredQuestions() {

            if (!this.rubric) {
                return []
            }

            const keyword = this.search.trim().toLowerCase()

            return this.rubric.questions.filter(question =>

                question.question.toLowerCase().includes(keyword) ||

                (question.description || '')
                    .toLowerCase().includes(keyword)

            )

        },


        // Calculate Marks Progress

        marksPercentage() {

            if (!this.rubric || !this.rubric.max_marks) {
                return 0
            }

            const percentage = Math.round(

                (this.rubric.total_marks /
                    this.rubric.max_marks) * 100

            )

            return Math.min(100, Math.max(0, percentage))

        },


        // Calculate Weightage Progress

        weightagePercentage() {

            if (!this.rubric) {
                return 0
            }

            return Math.min(
                100,
                Math.max(0, this.rubric.total_weightage)
            )

        },


        // Calculate Available Marks

        availableMarks() {

            if (!this.rubric) {
                return 0
            }

            if (this.isEditing) {

                return this.rubric.remaining_marks +
                    this.originalMarks

            }

            return this.rubric.remaining_marks

        },


        // Calculate Available Weightage

        availableWeightage() {

            if (!this.rubric) {
                return 0
            }

            if (this.isEditing) {

                return this.rubric.remaining_weightage +
                    this.originalWeightage

            }

            return this.rubric.remaining_weightage

        }

    },

    mounted() {

        this.loadExaminations()

    },

    methods: {

        // Handle API Errors

        handleError(error, defaultMessage) {

            const status = error.response?.status

            if (status === 401 ||
                status === 403 ||
                status === 422) {

                sessionStorage.removeItem('token')
                sessionStorage.removeItem('role')

                this.$router.push('/')

                return

            }

            this.errorMessage =
                error.response?.data?.message ||
                defaultMessage

        },


        // Load Examination Dropdown

        async loadExaminations() {

            this.loadingExams = true
            this.errorMessage = ''

            try {

                const response = await api.get(
                    '/examinations'
                )

                this.examinations = response.data

            }

            catch (error) {

                this.handleError(
                    error,
                    'Unable to load examinations.'
                )

            }

            finally {

                this.loadingExams = false

            }

        },


        // Change Selected Examination

        async changeExamination() {

            this.closeForm()

            this.search = ''
            this.successMessage = ''
            this.errorMessage = ''
            this.rubric = null

            if (this.selectedExamId) {

                await this.loadRubrics()

            }

        },


        // Load Rubric Details

        async loadRubrics() {

            if (!this.selectedExamId) {
                return
            }

            this.loading = true
            this.errorMessage = ''

            try {

                const response = await api.get(

                    `/examinations/${this.selectedExamId}/rubrics`

                )

                this.rubric = response.data

            }

            catch (error) {

                this.rubric = null

                this.handleError(
                    error,
                    'Unable to load rubric details.'
                )

            }

            finally {

                this.loading = false

            }

        },


        // Reset Form

        resetForm() {

            this.form = {
                question: '',
                description: '',
                marks: 1,
                weightage: 0
            }

            this.originalMarks = 0

            this.originalWeightage = 0

        },


        // Open Add Question Form

        openAddForm() {

            if (!this.rubric ||
                !this.rubric.can_modify ||
                this.rubric.remaining_marks <= 0) {

                return

            }

            this.resetForm()

            this.isEditing = false
            this.editingId = null
            this.showForm = true

            this.successMessage = ''
            this.errorMessage = ''

        },


        // Close Form

        closeForm() {

            this.showForm = false
            this.isEditing = false
            this.editingId = null
            this.errorMessage = ''

            this.resetForm()

        },


        // Validate Form

        validateForm() {

            if (!this.form.question.trim()) {

                return 'Question is required.'

            }

            if (!Number.isInteger(this.form.marks) ||
                this.form.marks <= 0) {

                return 'Marks must be a positive integer.'

            }

            if (this.form.marks > this.availableMarks) {

                return 'Marks exceed the available marks.'

            }

            if (!Number.isInteger(this.form.weightage) ||
                this.form.weightage < 0 ||
                this.form.weightage > 100) {

                return 'Weightage must be an integer between 0 and 100.'

            }

            if (this.form.weightage > this.availableWeightage) {

                return 'Weightage exceeds the available weightage.'

            }

            return ''

        },


        // Add or Update Question

        async saveQuestion() {

            if (this.saving ||
                !this.rubric ||
                !this.rubric.can_modify) {

                return

            }

            this.successMessage = ''
            this.errorMessage = ''

            const validationError = this.validateForm()

            if (validationError) {

                this.errorMessage = validationError

                return

            }

            this.saving = true

            try {

                let response

                if (this.isEditing) {

                    response = await api.put(

                        `/rubrics/${this.editingId}`,

                        this.form

                    )

                }

                else {

                    response = await api.post(

                        `/examinations/${this.selectedExamId}/rubrics`,

                        this.form

                    )

                }

                this.successMessage = response.data.message

                this.closeForm()

                await this.loadRubrics()

            }

            catch (error) {

                this.handleError(
                    error,
                    'Unable to save rubric question.'
                )

            }

            finally {

                this.saving = false

            }

        },


        // Edit Question

        editQuestion(question) {

            if (!this.rubric.can_modify) {
                return
            }

            this.successMessage = ''
            this.errorMessage = ''

            this.isEditing = true
            this.editingId = question.id
            this.showForm = true

            this.originalMarks = question.marks

            this.originalWeightage = question.weightage

            this.form = {
                question: question.question,
                description: question.description || '',
                marks: question.marks,
                weightage: question.weightage
            }

        },


        // Delete Question

        async deleteQuestion(question) {

            if (this.saving ||
                !this.rubric ||
                !this.rubric.can_modify) {

                return

            }

            const confirmed = window.confirm(

                `Are you sure you want to delete "${question.question}"?`

            )

            if (!confirmed) {
                return
            }

            this.successMessage = ''
            this.errorMessage = ''
            this.saving = true

            try {

                const response = await api.delete(

                    `/rubrics/${question.id}`

                )

                if (this.editingId === question.id) {

                    this.closeForm()

                }

                this.successMessage = response.data.message

                await this.loadRubrics()

            }

            catch (error) {

                this.handleError(
                    error,
                    'Unable to delete rubric question.'
                )

            }

            finally {

                this.saving = false

            }

        }

    }

}

</script>
