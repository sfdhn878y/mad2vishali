
<template>

    <div class="min-vh-100">

        <Navbar role="Admin" />

        <div class="d-flex flex-column flex-md-row">

            <Sidebar role="Admin" />

            <main class="gradex-content">

                <h2 class="gradex-page-title">
                    Student Management
                </h2>

                <p class="text-muted mb-4">
                    Manage registered student accounts and profiles.
                </p>

                <!-- Success Message -->

                <div
                    v-if="successMessage"
                    class="alert alert-success"
                >
                    {{ successMessage }}
                </div>

                <!-- Error Message -->

                <div
                    v-if="errorMessage"
                    class="alert alert-danger"
                >
                    {{ errorMessage }}
                </div>

                <!-- Student Statistics -->

                <div class="row g-3 mb-4">

                    <div class="col-md-4">

                        <div class="card gradex-card p-4">

                            <p class="text-muted mb-2">
                                Total Students
                            </p>

                            <h3 class="text-primary mb-0">
                                {{ loading ? '—' : students.length }}
                            </h3>

                        </div>

                    </div>

                    <div class="col-md-4">

                        <div class="card gradex-card p-4">

                            <p class="text-muted mb-2">
                                Active Students
                            </p>

                            <h3 class="text-success mb-0">
                                {{ loading ? '—' : activeStudents }}
                            </h3>

                        </div>

                    </div>

                    <div class="col-md-4">

                        <div class="card gradex-card p-4">

                            <p class="text-muted mb-2">
                                Blocked Students
                            </p>

                            <h3 class="text-danger mb-0">
                                {{ loading ? '—' : blockedStudents }}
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
                                placeholder="Search by name, email or phone..."
                            >

                        </div>

                        <div class="col-md-4">

                            <select
                                class="form-select"
                                v-model="statusFilter"
                            >

                                <option value="All">
                                    All Students
                                </option>

                                <option value="Active">
                                    Active Students
                                </option>

                                <option value="Blocked">
                                    Blocked Students
                                </option>

                            </select>

                        </div>

                    </div>

                </div>

                <!-- Edit Student Form -->

                <div
                    v-if="showForm"
                    class="card gradex-card p-4 mb-4"
                >

                    <h5 class="mb-3">
                        Edit Student Details
                    </h5>

                    <form @submit.prevent="saveStudent">

                        <div class="row g-3">

                            <!-- Name -->

                            <div class="col-md-6">

                                <label class="form-label">
                                    Full Name
                                </label>

                                <input
                                    type="text"
                                    class="form-control"
                                    v-model.trim="form.name"
                                    maxlength="50"
                                    required
                                >

                            </div>

                            <!-- Email -->

                            <div class="col-md-6">

                                <label class="form-label">
                                    Email Address
                                </label>

                                <input
                                    type="email"
                                    class="form-control"
                                    v-model.trim="form.email"
                                    maxlength="100"
                                    required
                                >

                            </div>

                            <!-- Phone Number -->

                            <div class="col-md-6">

                                <label class="form-label">
                                    Phone Number
                                </label>

                                <input
                                    type="tel"
                                    class="form-control"
                                    v-model.trim="form.phone"
                                    pattern="[0-9]{10}"
                                    maxlength="10"
                                    required
                                >

                            </div>

                            <!-- Address -->

                            <div class="col-12">

                                <label class="form-label">
                                    Address
                                </label>

                                <textarea
                                    class="form-control"
                                    v-model.trim="form.address"
                                    rows="3"
                                    maxlength="250"
                                    required
                                ></textarea>

                            </div>

                            <!-- Past Experience -->

                            <div class="col-12">

                                <label class="form-label">
                                    Past Experience
                                </label>

                                <textarea
                                    class="form-control"
                                    v-model.trim="form.past_experience"
                                    rows="3"
                                    placeholder="Enter previous experience, if any"
                                ></textarea>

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
                                    ? 'Updating...'
                                    : 'Update Student' }}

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

                <!-- Student Profile Details -->

                <div
                    v-if="selectedStudent"
                    class="card gradex-card p-4 mb-4"
                >

                    <div class="d-flex
                                justify-content-between
                                align-items-center mb-3">

                        <h5 class="mb-0">
                            Student Profile
                        </h5>

                        <button
                            class="btn btn-outline-secondary btn-sm"
                            @click="selectedStudent = null"
                        >
                            Close
                        </button>

                    </div>

                    <div class="row g-3">

                        <div class="col-md-6">

                            <strong>Student ID:</strong>

                            <p>{{ selectedStudent.id }}</p>

                        </div>

                        <div class="col-md-6">

                            <strong>Name:</strong>

                            <p>{{ selectedStudent.name }}</p>

                        </div>

                        <div class="col-md-6">

                            <strong>Email:</strong>

                            <p>{{ selectedStudent.email }}</p>

                        </div>

                        <div class="col-md-6">

                            <strong>Phone:</strong>

                            <p>{{ selectedStudent.phone || '-' }}</p>

                        </div>

                        <div class="col-12">

                            <strong>Address:</strong>

                            <p>{{ selectedStudent.address || '-' }}</p>

                        </div>

                        <div class="col-12">

                            <strong>Past Experience:</strong>

                            <p>

                                {{ selectedStudent.past_experience
                                    || 'Not provided' }}

                            </p>

                        </div>

                        <div class="col-md-6">

                            <strong>Account Status:</strong>

                            <p>

                                <span
                                    class="badge"
                                    :class="selectedStudent.is_blocked
                                        ? 'bg-danger'
                                        : 'bg-success'"
                                >

                                    {{ selectedStudent.is_blocked
                                        ? 'Blocked'
                                        : 'Active' }}

                                </span>

                            </p>

                        </div>

                    </div>

                </div>

                <!-- Registered Students Table -->

                <div class="card gradex-card p-4">

                    <h5 class="mb-3">

                        Registered Students
                        ({{ filteredStudents.length }})

                    </h5>

                    <div
                        v-if="loading"
                        class="text-center text-muted py-4"
                    >
                        Loading student details...
                    </div>

                    <div
                        v-else-if="loadFailed"
                        class="text-center py-4"
                    >

                        <p class="text-muted">
                            Unable to load students.
                        </p>

                        <button
                            class="btn btn-gradex"
                            @click="loadStudents"
                        >
                            Retry
                        </button>

                    </div>

                    <div v-else class="table-responsive">

                        <table class="table gradex-table table-hover">

                            <thead>

                                <tr>
                                    <th>ID</th>
                                    <th>Name</th>
                                    <th>Email</th>
                                    <th>Phone</th>
                                    <th>Status</th>
                                    <th>Actions</th>
                                </tr>

                            </thead>

                            <tbody>

                                <tr
                                    v-for="student in filteredStudents"
                                    :key="student.id"
                                >

                                    <td>{{ student.id }}</td>

                                    <td>{{ student.name }}</td>

                                    <td>{{ student.email }}</td>

                                    <td>{{ student.phone || '-' }}</td>

                                    <td>

                                        <span
                                            class="badge"
                                            :class="student.is_blocked
                                                ? 'bg-danger'
                                                : 'bg-success'"
                                        >

                                            {{ student.is_blocked
                                                ? 'Blocked'
                                                : 'Active' }}

                                        </span>

                                    </td>

                                    <td>

                                        <div class="d-flex flex-wrap gap-2">

                                            <!-- View -->

                                            <button
                                                class="btn btn-outline-info btn-sm"
                                                @click="viewStudent(student)"
                                                :disabled="saving"
                                            >
                                                View
                                            </button>

                                            <!-- Edit -->

                                            <button
                                                class="btn btn-outline-primary btn-sm"
                                                @click="editStudent(student)"
                                                :disabled="saving"
                                            >
                                                Edit
                                            </button>

                                            <!-- Block / Unblock -->

                                            <button
                                                class="btn btn-sm"
                                                :class="student.is_blocked
                                                    ? 'btn-outline-success'
                                                    : 'btn-outline-warning'"
                                                @click="toggleStatus(student)"
                                                :disabled="saving"
                                            >

                                                {{ student.is_blocked
                                                    ? 'Unblock'
                                                    : 'Block' }}

                                            </button>

                                            <!-- Delete -->

                                            <button
                                                class="btn btn-outline-danger btn-sm"
                                                @click="deleteStudent(student)"
                                                :disabled="saving"
                                            >
                                                Delete
                                            </button>

                                        </div>

                                    </td>

                                </tr>

                                <!-- Empty Table -->

                                <tr v-if="filteredStudents.length === 0">

                                    <td
                                        colspan="6"
                                        class="text-center text-muted py-4"
                                    >
                                        No students found.
                                    </td>

                                </tr>

                            </tbody>

                        </table>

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

    name: 'AdminStudents',

    components: {
        Navbar,
        Sidebar
    },

    data() {

        return {

            students: [],

            search: '',

            statusFilter: 'All',

            loading: false,

            loadFailed: false,

            saving: false,

            showForm: false,

            editingId: null,

            selectedStudent: null,

            successMessage: '',

            errorMessage: '',

            form: {
                name: '',
                email: '',
                phone: '',
                address: '',
                past_experience: ''
            }

        }

    },

    computed: {

        // Count Active Students

        activeStudents() {

            return this.students.filter(

                student => !student.is_blocked

            ).length

        },


        // Count Blocked Students

        blockedStudents() {

            return this.students.filter(

                student => student.is_blocked

            ).length

        },


        // Search and Filter Students

        filteredStudents() {

            const keyword = this.search.trim().toLowerCase()

            return this.students.filter(student => {

                const matchesSearch =

                    student.name.toLowerCase().includes(keyword) ||

                    student.email.toLowerCase().includes(keyword) ||

                    (student.phone || '').includes(keyword)

                const matchesStatus =

                    this.statusFilter === 'All' ||

                    (
                        this.statusFilter === 'Active' &&
                        !student.is_blocked
                    ) ||

                    (
                        this.statusFilter === 'Blocked' &&
                        student.is_blocked
                    )

                return matchesSearch && matchesStatus

            })

        }

    },

    mounted() {

        this.loadStudents()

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


        // Retrieve Students

        async loadStudents() {

            this.loading = true
            this.loadFailed = false
            this.errorMessage = ''

            try {

                const response = await api.get('/students')

                this.students = response.data

                // Refresh selected profile if open

                if (this.selectedStudent) {

                    this.selectedStudent = this.students.find(

                        student =>
                            student.id === this.selectedStudent.id

                    ) || null

                }

            }

            catch (error) {

                this.loadFailed = true

                this.handleError(
                    error,
                    'Unable to load students.'
                )

            }

            finally {

                this.loading = false

            }

        },


        // View Student Profile

        viewStudent(student) {

            this.closeForm()

            this.selectedStudent = student

            window.scrollTo({
                top: 0,
                behavior: 'smooth'
            })

        },


        // Reset Form

        resetForm() {

            this.form = {
                name: '',
                email: '',
                phone: '',
                address: '',
                past_experience: ''
            }

        },


        // Close Form

        closeForm() {

            this.showForm = false

            this.editingId = null

            this.errorMessage = ''

            this.resetForm()

        },


        // Edit Student

        editStudent(student) {

            this.selectedStudent = null

            this.successMessage = ''

            this.errorMessage = ''

            this.editingId = student.id

            this.showForm = true

            this.form = {
                name: student.name,
                email: student.email,
                phone: student.phone || '',
                address: student.address || '',
                past_experience: student.past_experience || ''
            }

            window.scrollTo({
                top: 0,
                behavior: 'smooth'
            })

        },


        // Validate Student Form

        validateForm() {

            if (
                !this.form.name.trim() ||
                !this.form.email.trim() ||
                !this.form.phone.trim() ||
                !this.form.address.trim()
            ) {

                return 'Please fill all required fields.'

            }

            if (!/^[0-9]{10}$/.test(this.form.phone)) {

                return 'Enter a valid 10-digit phone number.'

            }

            return ''

        },


        // Update Student Details

        async saveStudent() {

            if (this.saving || !this.editingId) {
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

                const response = await api.put(

                    `/students/${this.editingId}`,

                    this.form

                )

                this.successMessage = response.data.message

                this.closeForm()

                await this.loadStudents()

            }

            catch (error) {

                this.handleError(
                    error,
                    'Unable to update student details.'
                )

            }

            finally {

                this.saving = false

            }

        },


        // Block or Unblock Student

        async toggleStatus(student) {

            if (this.saving) {
                return
            }

            const action = student.is_blocked
                ? 'unblock'
                : 'block'

            const confirmed = window.confirm(

                `Are you sure you want to ${action} ${student.name}?`

            )

            if (!confirmed) {
                return
            }

            this.successMessage = ''

            this.errorMessage = ''

            this.saving = true

            try {

                const response = await api.patch(

                    `/students/${student.id}/status`,

                    {
                        is_blocked: !student.is_blocked
                    }

                )

                this.successMessage = response.data.message

                await this.loadStudents()

            }

            catch (error) {

                this.handleError(
                    error,
                    'Unable to update student status.'
                )

            }

            finally {

                this.saving = false

            }

        },


        // Delete Student

        async deleteStudent(student) {

            if (this.saving) {
                return
            }

            const confirmed = window.confirm(

                `Are you sure you want to permanently delete ${student.name}?`

            )

            if (!confirmed) {
                return
            }

            this.successMessage = ''

            this.errorMessage = ''

            this.saving = true

            try {

                const response = await api.delete(

                    `/students/${student.id}`

                )

                if (this.editingId === student.id) {

                    this.closeForm()

                }

                if (this.selectedStudent?.id === student.id) {

                    this.selectedStudent = null

                }

                this.successMessage = response.data.message

                await this.loadStudents()

            }

            catch (error) {

                this.handleError(
                    error,
                    'Unable to delete student.'
                )

            }

            finally {

                this.saving = false

            }

        }

    }

}

</script>
