
<template>

    <div class="min-vh-100">

        <Navbar role="Admin" />

        <div class="d-flex flex-column flex-md-row">

            <Sidebar role="Admin" />

            <main class="gradex-content">

                <h2 class="gradex-page-title">
                    Examiner Management
                </h2>

                <p class="text-muted mb-4">
                    Create and manage examiner accounts.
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

                <!-- Search and Add Examiner -->

                <div class="d-flex flex-wrap
                            justify-content-between
                            gap-3 mb-4">

                    <input
                        type="text"
                        class="form-control w-auto"
                        v-model="search"
                        placeholder="Search examiners..."
                    >

                    <button
                        class="btn btn-gradex"
                        @click="openAddForm"
                        :disabled="saving"
                    >
                        + Add Examiner
                    </button>

                </div>

                <!-- Add / Edit Examiner Form -->

                <div v-if="showForm"
                     class="card gradex-card p-4 mb-4">

                    <h5 class="mb-3">

                        {{ isEditing
                            ? 'Edit Examiner'
                            : 'Add Examiner' }}

                    </h5>

                    <form @submit.prevent="saveExaminer">

                        <div class="row g-3">

                            <!-- Full Name -->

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
                                    maxlength="10"
                                    pattern="[0-9]{10}"
                                    required
                                >

                            </div>

                            <!-- Department -->

                            <div class="col-md-6">

                                <label class="form-label">
                                    Department
                                </label>

                                <input
                                    type="text"
                                    class="form-control"
                                    v-model.trim="form.department"
                                    maxlength="100"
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
                                    maxlength="250"
                                    rows="2"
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
                                    placeholder="Enter previous teaching or professional experience"
                                ></textarea>

                            </div>

                            <!-- Password -->

                            <div class="col-md-6">

                                <label class="form-label">

                                    {{ isEditing
                                        ? 'New Password (Optional)'
                                        : 'Password' }}

                                </label>

                                <input
                                    type="text"
                                    class="form-control"
                                    v-model="form.password"
                                    maxlength="128"
                                    :required="!isEditing"
                                    autocomplete="off"
                                >

                                <small
                                    v-if="isEditing"
                                    class="text-muted"
                                >
                                    Leave blank to retain the existing password.
                                </small>

                            </div>

                        </div>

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
                                        ? 'Update Examiner'
                                        : 'Save Examiner' }}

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

                <!-- Examiner Table -->

                <div class="card gradex-card p-4">

                    <h5 class="mb-3">

                        All Examiners ({{ filteredExaminers.length }})

                    </h5>

                    <div
                        v-if="loading"
                        class="text-center text-muted py-4"
                    >
                        Loading examiners...
                    </div>

                    <div v-else class="table-responsive">

                        <table class="table gradex-table table-hover">

                            <thead>

                                <tr>
                                    <th>Name</th>
                                    <th>Email</th>
                                    <th>Phone</th>
                                    <th>Department</th>
                                    <th>Status</th>
                                    <th>Actions</th>
                                </tr>

                            </thead>

                            <tbody>

                                <tr
                                    v-for="examiner in filteredExaminers"
                                    :key="examiner.id"
                                >

                                    <td>
                                        {{ examiner.name }}
                                    </td>

                                    <td>
                                        {{ examiner.email }}
                                    </td>

                                    <td>
                                        {{ examiner.phone }}
                                    </td>

                                    <td>
                                        {{ examiner.department }}
                                    </td>

                                    <td>

                                        <span
                                            :class="examiner.is_blocked
                                                ? 'badge bg-danger'
                                                : 'badge bg-success'"
                                        >

                                            {{ examiner.is_blocked
                                                ? 'Blocked'
                                                : 'Active' }}

                                        </span>

                                    </td>

                                    <td>

                                        <div class="d-flex flex-wrap gap-2">

                                            <!-- Edit -->

                                            <button
                                                class="btn btn-outline-primary btn-sm"
                                                @click="editExaminer(examiner)"
                                                :disabled="saving"
                                            >
                                                Edit
                                            </button>

                                            <!-- Block / Unblock -->

                                            <button
                                                :class="examiner.is_blocked
                                                    ? 'btn btn-outline-success btn-sm'
                                                    : 'btn btn-outline-warning btn-sm'"
                                                @click="toggleStatus(examiner)"
                                                :disabled="saving"
                                            >

                                                {{ examiner.is_blocked
                                                    ? 'Unblock'
                                                    : 'Block' }}

                                            </button>

                                            <!-- Delete -->

                                            <button
                                                class="btn btn-outline-danger btn-sm"
                                                @click="deleteExaminer(examiner)"
                                                :disabled="saving"
                                            >
                                                Delete
                                            </button>

                                        </div>

                                    </td>

                                </tr>

                                <!-- Empty Table -->

                                <tr v-if="filteredExaminers.length === 0">

                                    <td
                                        colspan="6"
                                        class="text-center text-muted py-4"
                                    >

                                        {{ errorMessage && examiners.length === 0
                                            ? 'Examiner records unavailable.'
                                            : 'No examiners found.' }}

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

    name: 'AdminExaminers',

    components: {
        Navbar,
        Sidebar
    },

    data() {

        return {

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
                name: '',
                email: '',
                phone: '',
                address: '',
                department: '',
                past_experience: '',
                password: ''
            }

        }

    },

    computed: {

        filteredExaminers() {

            const keyword = this.search.trim().toLowerCase()

            return this.examiners.filter(examiner =>

                examiner.name.toLowerCase().includes(keyword) ||

                examiner.email.toLowerCase().includes(keyword) ||

                (examiner.department || '')
                    .toLowerCase().includes(keyword)

            )

        }

    },

    mounted() {

        this.loadExaminers()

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


        // Retrieve All Examiners

        async loadExaminers() {

            this.loading = true
            this.errorMessage = ''

            try {

                const response = await api.get('/examiners')

                this.examiners = response.data

            }

            catch (error) {

                this.handleError(
                    error,
                    'Unable to load examiners.'
                )

            }

            finally {

                this.loading = false

            }

        },


        // Reset Form

        resetForm() {

            this.form = {
                name: '',
                email: '',
                phone: '',
                address: '',
                department: '',
                past_experience: '',
                password: ''
            }

        },


        // Open Add Examiner Form

        openAddForm() {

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


        // Add or Update Examiner

        async saveExaminer() {

            if (this.saving) {
                return
            }

            this.successMessage = ''
            this.errorMessage = ''

            // Validate Required Fields

            if (!this.form.name ||
                !this.form.email ||
                !this.form.phone ||
                !this.form.address ||
                !this.form.department) {

                this.errorMessage =
                    'Please fill all required fields.'

                return

            }

            // Validate Phone Number

            if (!/^[0-9]{10}$/.test(this.form.phone)) {

                this.errorMessage =
                    'Enter a valid 10-digit phone number.'

                return

            }

            // Validate Password

            if (!this.isEditing &&
                !this.form.password.trim()) {

                this.errorMessage =
                    'Password is required.'

                return

            }

            if (this.form.password &&
                !this.form.password.trim()) {

                this.errorMessage =
                    'Password cannot contain only spaces.'

                return

            }

            this.saving = true

            try {

                let response

                // Update Existing Examiner

                if (this.isEditing) {

                    response = await api.put(
                        `/examiners/${this.editingId}`,
                        this.form
                    )

                }

                // Create New Examiner

                else {

                    response = await api.post(
                        '/examiners',
                        this.form
                    )

                }

                this.successMessage = response.data.message

                this.closeForm()

                await this.loadExaminers()

            }

            catch (error) {

                this.handleError(
                    error,
                    'Unable to save examiner.'
                )

            }

            finally {

                this.saving = false

            }

        },


        // Open Edit Examiner Form

        editExaminer(examiner) {

            this.successMessage = ''
            this.errorMessage = ''

            this.isEditing = true
            this.editingId = examiner.id
            this.showForm = true

            this.form = {
                name: examiner.name,
                email: examiner.email,
                phone: examiner.phone || '',
                address: examiner.address || '',
                department: examiner.department || '',
                past_experience: examiner.past_experience || '',
                password: ''
            }

        },


        // Block or Unblock Examiner

        async toggleStatus(examiner) {

            if (this.saving) {
                return
            }

            const action = examiner.is_blocked
                ? 'unblock'
                : 'block'

            const confirmed = window.confirm(
                `Are you sure you want to ${action} ${examiner.name}?`
            )

            if (!confirmed) {
                return
            }

            this.successMessage = ''
            this.errorMessage = ''
            this.saving = true

            try {

                const response = await api.patch(
                    `/examiners/${examiner.id}/status`,
                    {
                        is_blocked: !examiner.is_blocked
                    }
                )

                this.successMessage = response.data.message

                await this.loadExaminers()

            }

            catch (error) {

                this.handleError(
                    error,
                    'Unable to update examiner status.'
                )

            }

            finally {

                this.saving = false

            }

        },


        // Delete Examiner

        async deleteExaminer(examiner) {

            if (this.saving) {
                return
            }

            const confirmed = window.confirm(
                `Are you sure you want to delete ${examiner.name}?`
            )

            if (!confirmed) {
                return
            }

            this.successMessage = ''
            this.errorMessage = ''
            this.saving = true

            try {

                const response = await api.delete(
                    `/examiners/${examiner.id}`
                )

                if (this.editingId === examiner.id) {

                    this.closeForm()

                }

                this.successMessage = response.data.message

                await this.loadExaminers()

            }

            catch (error) {

                this.handleError(
                    error,
                    'Unable to delete examiner.'
                )

            }

            finally {

                this.saving = false

            }

        }

    }

}

</script>
