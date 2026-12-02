
<template>

    <div class="min-vh-100">

        <Navbar role="Admin" />

        <div class="d-flex flex-column flex-md-row">

            <Sidebar role="Admin" />

            <main class="gradex-content">

                <h2 class="gradex-page-title">
                    Examination Management
                </h2>

                <p class="text-muted mb-4">
                    Create examinations and manage examination schedules.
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

                <!-- Search and Add Examination -->

                <div class="d-flex flex-wrap
                            justify-content-between
                            gap-3 mb-4">

                    <input
                        type="text"
                        class="form-control w-auto"
                        v-model="search"
                        placeholder="Search examinations..."
                    >

                    <button
                        class="btn btn-gradex"
                        @click="openAddForm"
                        :disabled="saving || loading"
                    >
                        + Add Examination
                    </button>

                </div>

                <!-- Add / Edit Examination Form -->

                <div v-if="showForm"
                     class="card gradex-card p-4 mb-4">

                    <h5 class="mb-4">

                        {{ isEditing
                            ? 'Edit Examination'
                            : 'Add Examination' }}

                    </h5>

                    <form @submit.prevent="saveExamination">

                        <div class="row g-3">

                            <!-- Examination Name -->

                            <div class="col-md-6">

                                <label class="form-label">
                                    Examination Name
                                </label>

                                <input
                                    type="text"
                                    class="form-control"
                                    v-model.trim="form.exam_name"
                                    maxlength="100"
                                    required
                                >

                            </div>

                            <!-- Examination Type -->

                            <div class="col-md-6">

                                <label class="form-label">
                                    Examination Type
                                </label>

                                <select
                                    class="form-select"
                                    v-model="form.exam_type"
                                    required
                                >

                                    <option value="Viva">
                                        Viva
                                    </option>

                                    <option value="Practical">
                                        Practical
                                    </option>

                                    <option value="Project Evaluation">
                                        Project Evaluation
                                    </option>

                                    <option value="Oral Examination">
                                        Oral Examination
                                    </option>

                                </select>

                            </div>

                            <!-- Course Selection -->

                            <div class="col-md-6">

                                <label class="form-label">
                                    Select Course
                                </label>

                                <select
                                    class="form-select"
                                    v-model="form.course_id"
                                    required
                                >

                                    <option disabled value="">
                                        Select a course
                                    </option>

                                    <option
                                        v-for="course in activeCourses"
                                        :key="course.id"
                                        :value="course.id"
                                    >

                                        {{ course.course_code }} -
                                        {{ course.course_name }}

                                    </option>

                                </select>

                            </div>

                            <!-- Examiner Selection -->

                            <div class="col-md-6">

                                <label class="form-label">
                                    Assign Examiner
                                </label>

                                <select
                                    class="form-select"
                                    v-model="form.examiner_id"
                                    required
                                >

                                    <option disabled value="">
                                        Select an examiner
                                    </option>

                                    <option
                                        v-for="examiner in activeExaminers"
                                        :key="examiner.id"
                                        :value="examiner.id"
                                    >

                                        {{ examiner.name }} -
                                        {{ examiner.department }}

                                    </option>

                                </select>

                            </div>

                            <!-- Duration -->

                            <div class="col-md-6">

                                <label class="form-label">
                                    Duration (Minutes)
                                </label>

                                <input
                                    type="number"
                                    class="form-control"
                                    v-model.number="form.duration"
                                    min="1"
                                    step="1"
                                    required
                                >

                            </div>

                            <!-- Maximum Marks -->

                            <div class="col-md-6">

                                <label class="form-label">
                                    Maximum Marks
                                </label>

                                <input
                                    type="number"
                                    class="form-control"
                                    v-model.number="form.max_marks"
                                    min="1"
                                    step="1"
                                    required
                                >

                            </div>

                            <!-- Description -->

                            <div class="col-12">

                                <label class="form-label">
                                    Examination Description
                                </label>

                                <textarea
                                    class="form-control"
                                    v-model.trim="form.exam_description"
                                    rows="3"
                                    required
                                ></textarea>

                            </div>

                        </div>

                        <hr class="my-4">

                        <!-- Slot Creation Timeline -->

                        <h6 class="mb-3">
                            Slot Creation Window
                        </h6>

                        <div class="row g-3 mb-4">

                            <div class="col-md-6">

                                <label class="form-label">
                                    Slot Creation Start
                                </label>

                                <input
                                    type="datetime-local"
                                    class="form-control"
                                    v-model="form.slot_create_start_date"
                                    required
                                >

                            </div>

                            <div class="col-md-6">

                                <label class="form-label">
                                    Slot Creation End
                                </label>

                                <input
                                    type="datetime-local"
                                    class="form-control"
                                    v-model="form.slot_create_end_date"
                                    required
                                >

                            </div>

                        </div>

                        <!-- Booking Timeline -->

                        <h6 class="mb-3">
                            Student Booking Window
                        </h6>

                        <div class="row g-3 mb-4">

                            <div class="col-md-6">

                                <label class="form-label">
                                    Booking Start
                                </label>

                                <input
                                    type="datetime-local"
                                    class="form-control"
                                    v-model="form.booking_start_time"
                                    required
                                >

                            </div>

                            <div class="col-md-6">

                                <label class="form-label">
                                    Booking End
                                </label>

                                <input
                                    type="datetime-local"
                                    class="form-control"
                                    v-model="form.booking_end_time"
                                    required
                                >

                            </div>

                        </div>

                        <!-- Examination Timeline -->

                        <h6 class="mb-3">
                            Examination Period
                        </h6>

                        <div class="row g-3">

                            <div class="col-md-6">

                                <label class="form-label">
                                    Examination Start Date
                                </label>

                                <input
                                    type="date"
                                    class="form-control"
                                    v-model="form.exam_start_date"
                                    required
                                >

                            </div>

                            <div class="col-md-6">

                                <label class="form-label">
                                    Examination End Date
                                </label>

                                <input
                                    type="date"
                                    class="form-control"
                                    v-model="form.exam_end_date"
                                    required
                                >

                            </div>

                        </div>

                        <small class="text-muted d-block mt-3">
                            All examination schedules use Indian Standard Time (IST).
                        </small>

                        <!-- Form Buttons -->

                        <div class="mt-4 d-flex gap-2">

                            <button
                                type="submit"
                                class="btn btn-gradex"
                                :disabled="saving"
                            >

                                {{ saving
                                    ? 'Saving...'
                                    : isEditing
                                        ? 'Update Examination'
                                        : 'Save Examination' }}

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

                <!-- Examination List -->

                <h5 class="mb-3">

                    All Examinations
                    ({{ filteredExaminations.length }})

                </h5>

                <div
                    v-if="loading"
                    class="card gradex-card p-4 text-center"
                >
                    Loading examinations...
                </div>

                <div
                    v-else-if="filteredExaminations.length === 0"
                    class="card gradex-card p-4 text-center text-muted"
                >

                    {{ errorMessage && examinations.length === 0
                        ? 'Examination records unavailable.'
                        : 'No examinations found.' }}

                </div>

                <div v-else class="row g-3">

                    <div
                        v-for="exam in filteredExaminations"
                        :key="exam.id"
                        class="col-xl-6"
                    >

                        <div class="card gradex-card p-4 h-100">

                            <!-- Examination Header -->

                            <div class="d-flex justify-content-between
                                        align-items-start gap-2">

                                <h5 class="mb-1">

                                    {{ exam.exam_name }}

                                </h5>

                                <span
                                    :class="exam.status === 'Draft'
                                        ? 'badge bg-secondary'
                                        : 'badge bg-primary'"
                                >

                                    {{ exam.status }}

                                </span>

                            </div>

                            <p class="text-muted small">

                                {{ exam.exam_type }}

                            </p>

                            <p>

                                {{ exam.exam_description }}

                            </p>

                            <!-- Examination Details -->

                            <div class="row g-2 small">

                                <div class="col-md-6">

                                    <strong>Course:</strong>
                                    {{ exam.course_name }}

                                </div>

                                <div class="col-md-6">

                                    <strong>Examiner:</strong>
                                    {{ exam.examiner_name }}

                                </div>

                                <div class="col-md-6">

                                    <strong>Duration:</strong>
                                    {{ exam.duration }} minutes

                                </div>

                                <div class="col-md-6">

                                    <strong>Maximum Marks:</strong>
                                    {{ exam.max_marks }}

                                </div>

                            </div>

                            <hr>

                            <!-- Examination Timeline -->

                            <h6>Examination Timeline</h6>

                            <div class="small">

                                <p class="mb-2">

                                    <strong>Slot Creation:</strong>
                                    <br>

                                    {{ formatDateTime(
                                        exam.slot_create_start_date
                                    ) }}

                                    to

                                    {{ formatDateTime(
                                        exam.slot_create_end_date
                                    ) }}

                                </p>

                                <p class="mb-2">

                                    <strong>Student Booking:</strong>
                                    <br>

                                    {{ formatDateTime(
                                        exam.booking_start_time
                                    ) }}

                                    to

                                    {{ formatDateTime(
                                        exam.booking_end_time
                                    ) }}

                                </p>

                                <p class="mb-2">

                                    <strong>Examination Period:</strong>
                                    <br>

                                    {{ formatDate(exam.exam_start_date) }}

                                    to

                                    {{ formatDate(exam.exam_end_date) }}

                                </p>

                            </div>

                            <hr>

                            <!-- Examination Controls -->

                            <div class="d-flex justify-content-between
                                        align-items-center mb-2">

                                <span>Slot Creation</span>

                                <span
                                    :class="exam.slot_open
                                        ? 'badge bg-success'
                                        : 'badge bg-danger'"
                                >

                                    {{ exam.slot_open
                                        ? 'Enabled'
                                        : 'Disabled' }}

                                </span>

                            </div>

                            <div class="d-flex justify-content-between
                                        align-items-center mb-2">

                                <span>Student Booking</span>

                                <span
                                    :class="exam.booking_open
                                        ? 'badge bg-success'
                                        : 'badge bg-danger'"
                                >

                                    {{ exam.booking_open
                                        ? 'Enabled'
                                        : 'Disabled' }}

                                </span>

                            </div>

                            <div class="d-flex justify-content-between
                                        align-items-center mb-3">

                                <span>Results</span>

                                <span
                                    :class="exam.results_published
                                        ? 'badge bg-success'
                                        : 'badge bg-secondary'"
                                >

                                    {{ exam.results_published
                                        ? 'Published'
                                        : 'Not Published' }}

                                </span>

                            </div>

                            <!-- Action Buttons -->

                            <div class="d-flex flex-wrap gap-2 mt-auto">

                                <button
                                    class="btn btn-outline-primary btn-sm"
                                    @click="editExamination(exam)"
                                    :disabled="saving ||
                                        exam.results_published ||
                                        exam.slot_open ||
                                        exam.booking_open"
                                >
                                    Edit
                                </button>

                                <button
                                    class="btn btn-outline-success btn-sm"
                                    @click="toggleControl(exam, 'slot_open')"
                                    :disabled="saving ||
                                        exam.results_published ||
                                        exam.booking_open"
                                >

                                    {{ exam.slot_open
                                        ? 'Close Slots'
                                        : 'Open Slots' }}

                                </button>

                                <button
                                    class="btn btn-outline-warning btn-sm"
                                    @click="toggleControl(exam, 'booking_open')"
                                    :disabled="saving ||
                                        exam.results_published ||
                                        exam.slot_open"
                                >

                                    {{ exam.booking_open
                                        ? 'Close Booking'
                                        : 'Open Booking' }}

                                </button>

                                <button
                                    class="btn btn-outline-danger btn-sm"
                                    @click="deleteExamination(exam)"
                                    :disabled="saving ||
                                        exam.results_published ||
                                        exam.slot_open ||
                                        exam.booking_open"
                                >
                                    Delete
                                </button>

                            </div>

                        </div>

                    </div>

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

    name: 'AdminExaminations',

    components: {
        Navbar,
        Sidebar
    },

    data() {

        return {

            examinations: [],

            courses: [],

            examiners: [],

            search: '',

            loading: false,

            saving: false,

            showForm: false,

            isEditing: false,

            editingId: null,

            successMessage: '',

            errorMessage: '',

            form: {
                exam_name: '',
                exam_description: '',
                exam_type: 'Viva',
                duration: 30,
                max_marks: 100,
                course_id: '',
                examiner_id: '',
                slot_create_start_date: '',
                slot_create_end_date: '',
                booking_start_time: '',
                booking_end_time: '',
                exam_start_date: '',
                exam_end_date: ''
            }

        }

    },

    computed: {

        // Retrieve Only Active Courses

        activeCourses() {

            return this.courses.filter(
                course => course.status === 'Active'
            )

        },


        // Retrieve Only Unblocked Examiners

        activeExaminers() {

            return this.examiners.filter(
                examiner => !examiner.is_blocked
            )

        },


        // Search Examinations

        filteredExaminations() {

            const keyword = this.search.trim().toLowerCase()

            return this.examinations.filter(exam =>

                exam.exam_name.toLowerCase().includes(keyword) ||

                exam.exam_type.toLowerCase().includes(keyword) ||

                (exam.course_name || '')
                    .toLowerCase().includes(keyword) ||

                (exam.examiner_name || '')
                    .toLowerCase().includes(keyword)

            )

        }

    },

    mounted() {

        this.loadPageData()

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


        // Retrieve Initial Page Data

        async loadPageData() {

            this.loading = true
            this.errorMessage = ''

            try {

                const [
                    examResponse,
                    courseResponse,
                    examinerResponse
                ] = await Promise.all([

                    api.get('/examinations'),

                    api.get('/courses'),

                    api.get('/examiners')

                ])

                this.examinations = examResponse.data

                this.courses = courseResponse.data

                this.examiners = examinerResponse.data

            }

            catch (error) {

                this.handleError(
                    error,
                    'Unable to load examination details.'
                )

            }

            finally {

                this.loading = false

            }

        },


        // Refresh Examination Records

        async loadExaminations() {

            this.loading = true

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

                this.loading = false

            }

        },


        // Reset Form

        resetForm() {

            this.form = {
                exam_name: '',
                exam_description: '',
                exam_type: 'Viva',
                duration: 30,
                max_marks: 100,
                course_id: '',
                examiner_id: '',
                slot_create_start_date: '',
                slot_create_end_date: '',
                booking_start_time: '',
                booking_end_time: '',
                exam_start_date: '',
                exam_end_date: ''
            }

        },


        // Open Add Examination Form

        openAddForm() {

            this.successMessage = ''
            this.errorMessage = ''

            if (this.activeCourses.length === 0) {

                this.errorMessage =
                    'Create an active course before adding an examination.'

                return

            }

            if (this.activeExaminers.length === 0) {

                this.errorMessage =
                    'Create an active examiner before adding an examination.'

                return

            }

            this.resetForm()

            this.isEditing = false
            this.editingId = null
            this.showForm = true

        },


        // Close Form

        closeForm() {

            this.showForm = false
            this.isEditing = false
            this.editingId = null
            this.errorMessage = ''

            this.resetForm()

        },


        // Validate Examination Form

        validateForm() {

            if (!this.form.exam_name ||
                !this.form.exam_description ||
                !this.form.course_id ||
                !this.form.examiner_id) {

                return 'Please fill all required fields.'

            }

            if (!Number.isInteger(this.form.duration) ||
                this.form.duration < 1) {

                return 'Enter a valid examination duration.'

            }

            if (!Number.isInteger(this.form.max_marks) ||
                this.form.max_marks < 1) {

                return 'Enter valid maximum marks.'

            }

            if (!this.form.slot_create_start_date ||
                !this.form.slot_create_end_date ||
                !this.form.booking_start_time ||
                !this.form.booking_end_time ||
                !this.form.exam_start_date ||
                !this.form.exam_end_date) {

                return 'Please enter all examination dates.'

            }

            if (this.form.slot_create_start_date >=
                this.form.slot_create_end_date) {

                return 'Invalid slot creation window.'

            }

            if (this.form.booking_start_time >=
                this.form.booking_end_time) {

                return 'Invalid booking window.'

            }

            if (this.form.slot_create_end_date >
                this.form.booking_start_time) {

                return 'Booking must begin after slot creation ends.'

            }

            if (this.form.exam_start_date >
                this.form.exam_end_date) {

                return 'Invalid examination period.'

            }

           // Booking must close on or before the examination start date
const bookingEndDate =
    this.form.booking_end_time.split('T')[0]

if (bookingEndDate > this.form.exam_start_date) {

    return 'Booking must close on or before the examination start date.'

}

return ''

},

        // Add or Update Examination

        async saveExamination() {

            if (this.saving) {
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

                const payload = {

                    ...this.form,

                    course_id: Number(this.form.course_id),

                    examiner_id: Number(this.form.examiner_id)

                }

                if (this.isEditing) {

                    response = await api.put(
                        `/examinations/${this.editingId}`,
                        payload
                    )

                }

                else {

                    response = await api.post(
                        '/examinations',
                        payload
                    )

                }

                this.successMessage = response.data.message

                this.closeForm()

                await this.loadExaminations()

            }

            catch (error) {

                this.handleError(
                    error,
                    'Unable to save examination.'
                )

            }

            finally {

                this.saving = false

            }

        },


        // Edit Examination

        editExamination(exam) {

            this.successMessage = ''
            this.errorMessage = ''

            this.isEditing = true
            this.editingId = exam.id
            this.showForm = true

            this.form = {

                exam_name: exam.exam_name,

                exam_description: exam.exam_description,

                exam_type: exam.exam_type,

                duration: exam.duration,

                max_marks: exam.max_marks,

                course_id: exam.course_id,

                examiner_id: exam.examiner_id,

                slot_create_start_date:
                    exam.slot_create_start_date.slice(0, 16),

                slot_create_end_date:
                    exam.slot_create_end_date.slice(0, 16),

                booking_start_time:
                    exam.booking_start_time.slice(0, 16),

                booking_end_time:
                    exam.booking_end_time.slice(0, 16),

                exam_start_date: exam.exam_start_date,

                exam_end_date: exam.exam_end_date

            }

            window.scrollTo({
                top: 0,
                behavior: 'smooth'
            })

        },


        // Open or Close Slot Creation / Booking

        async toggleControl(exam, field) {

            if (this.saving) {
                return
            }

            const newValue = !exam[field]

            const action = newValue
                ? 'open'
                : 'close'

            const control = field === 'slot_open'
                ? 'slot creation'
                : 'student booking'

            const confirmed = window.confirm(

                `Are you sure you want to ${action} ${control}?`

            )

            if (!confirmed) {
                return
            }

            this.successMessage = ''
            this.errorMessage = ''
            this.saving = true

            try {

                const response = await api.patch(

                    `/examinations/${exam.id}/controls`,

                    {
                        [field]: newValue
                    }

                )

                this.successMessage = response.data.message

                await this.loadExaminations()

            }

            catch (error) {

                this.handleError(
                    error,
                    'Unable to update examination controls.'
                )

            }

            finally {

                this.saving = false

            }

        },


        // Delete Examination

        async deleteExamination(exam) {

            if (this.saving) {
                return
            }

            const confirmed = window.confirm(

                `Are you sure you want to delete ${exam.exam_name}?`

            )

            if (!confirmed) {
                return
            }

            this.successMessage = ''
            this.errorMessage = ''
            this.saving = true

            try {

                const response = await api.delete(
                    `/examinations/${exam.id}`
                )

                if (this.editingId === exam.id) {

                    this.closeForm()

                }

                this.successMessage = response.data.message

                await this.loadExaminations()

            }

            catch (error) {

                this.handleError(
                    error,
                    'Unable to delete examination.'
                )

            }

            finally {

                this.saving = false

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


        // Format Date and Time

        formatDateTime(value) {

            if (!value) {
                return '-'
            }

            const [date, time] = value.split('T')

            return `${this.formatDate(date)} ${time.slice(0, 5)}`

        }

    }

}

</script>

