
<template>

    <div class="min-vh-100">

        <Navbar role="Admin" />

        <div class="d-flex flex-column flex-md-row">

            <Sidebar role="Admin" />

            <main class="gradex-content">

                <h2 class="gradex-page-title">
                    Course Management
                </h2>

                <p class="text-muted mb-4">
                    Create and manage courses.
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

                <!-- Search and Add Course -->

                <div class="d-flex flex-wrap
                            justify-content-between
                            gap-3 mb-4">

                    <input
                        type="text"
                        class="form-control w-auto"
                        v-model="search"
                        placeholder="Search courses..."
                    >

                    <button
                        class="btn btn-gradex"
                        @click="openAddForm"
                        :disabled="saving"
                    >
                        + Add Course
                    </button>

                </div>

                <!-- Add / Edit Course Form -->

                <div v-if="showForm"
                     class="card gradex-card p-4 mb-4">

                    <h5 class="mb-3">

                        {{ isEditing ? 'Edit Course' : 'Add Course' }}

                    </h5>

                    <form @submit.prevent="saveCourse">

                        <div class="row g-3">

                            <!-- Course Code -->

                            <div class="col-md-6">

                                <label class="form-label">
                                    Course Code
                                </label>

                                <input
                                    type="text"
                                    class="form-control"
                                    v-model.trim="form.course_code"
                                    maxlength="50"
                                    placeholder="Example: CS101"
                                    required
                                >

                            </div>

                            <!-- Course Name -->

                            <div class="col-md-6">

                                <label class="form-label">
                                    Course Name
                                </label>

                                <input
                                    type="text"
                                    class="form-control"
                                    v-model.trim="form.course_name"
                                    maxlength="100"
                                    required
                                >

                            </div>

                            <!-- Course Description -->

                            <div class="col-12">

                                <label class="form-label">
                                    Course Description
                                </label>

                                <textarea
                                    class="form-control"
                                    v-model.trim="form.course_description"
                                    rows="3"
                                    required
                                ></textarea>

                            </div>

                            <!-- Course Duration -->

                            <div class="col-md-6">

                                <label class="form-label">
                                    Duration (Weeks)
                                </label>

                                <input
                                    type="number"
                                    class="form-control"
                                    v-model.number="form.course_duration"
                                    min="1"
                                    step="1"
                                    required
                                >

                            </div>

                            <!-- Course Status -->

                            <div class="col-md-6">

                                <label class="form-label">
                                    Status
                                </label>

                                <select
                                    class="form-select"
                                    v-model="form.status"
                                >

                                    <option value="Active">
                                        Active
                                    </option>

                                    <option value="Inactive">
                                        Inactive
                                    </option>

                                </select>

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
                                        ? 'Update Course'
                                        : 'Save Course' }}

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

                <!-- Course Table -->

                <div class="card gradex-card p-4">

                    <h5 class="mb-3">

                        All Courses ({{ filteredCourses.length }})

                    </h5>

                    <!-- Loading Message -->

                    <div v-if="loading"
                         class="text-center text-muted py-4">

                        Loading courses...

                    </div>

                    <div v-else class="table-responsive">

                        <table class="table gradex-table table-hover">

                            <thead>

                                <tr>
                                    <th>Course Code</th>
                                    <th>Course Name</th>
                                    <th>Description</th>
                                    <th>Duration</th>
                                    <th>Status</th>
                                    <th>Actions</th>
                                </tr>

                            </thead>

                            <tbody>

                                <tr
                                    v-for="course in filteredCourses"
                                    :key="course.id"
                                >

                                    <td>
                                        {{ course.course_code }}
                                    </td>

                                    <td>
                                        {{ course.course_name }}
                                    </td>

                                    <td>
                                        {{ course.course_description }}
                                    </td>

                                    <td>
                                        {{ course.course_duration }} weeks
                                    </td>

                                    <td>

                                        <span
                                            :class="course.status === 'Active'
                                                ? 'badge bg-success'
                                                : 'badge bg-secondary'"
                                        >

                                            {{ course.status }}

                                        </span>

                                    </td>

                                    <td>

                                        <div class="d-flex gap-2">

                                            <button
                                                class="btn btn-outline-primary btn-sm"
                                                @click="editCourse(course)"
                                                :disabled="saving"
                                            >
                                                Edit
                                            </button>

                                            <button
                                                class="btn btn-outline-danger btn-sm"
                                                @click="deleteCourse(course)"
                                                :disabled="saving"
                                            >
                                                Delete
                                            </button>

                                        </div>

                                    </td>

                                </tr>

                                <!-- Empty Table Message -->

                                <tr v-if="filteredCourses.length === 0">

                                    <td colspan="6"
                                        class="text-center text-muted py-4">

                                        {{ errorMessage && courses.length === 0
                                            ? 'Course records unavailable.'
                                            : 'No courses found.' }}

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

    name: 'AdminCourses',

    components: {
        Navbar,
        Sidebar
    },

    data() {

        return {

            courses: [],

            search: '',

            loading: false,

            saving: false,

            showForm: false,

            isEditing: false,

            editingId: null,

            successMessage: '',

            errorMessage: '',

            form: {
                course_code: '',
                course_name: '',
                course_description: '',
                course_duration: 1,
                status: 'Active'
            }

        }

    },

    computed: {

        filteredCourses() {

            const keyword = this.search.trim().toLowerCase()

            return this.courses.filter(course =>

                course.course_code.toLowerCase().includes(keyword) ||

                course.course_name.toLowerCase().includes(keyword)

            )

        }

    },

    mounted() {

        this.loadCourses()

    },

    methods: {

        // Handle API Errors

        handleError(error, defaultMessage) {

            const status = error.response?.status

            if (status === 401 || status === 403 || status === 422) {

                sessionStorage.removeItem('token')
                sessionStorage.removeItem('role')

                this.$router.push('/')

                return

            }

            this.errorMessage =
                error.response?.data?.message ||
                defaultMessage

        },


        // Retrieve Courses

        async loadCourses() {

            this.loading = true
            this.errorMessage = ''

            try {

                const response = await api.get('/courses')

                this.courses = response.data

            }

            catch (error) {

                this.handleError(
                    error,
                    'Unable to load courses.'
                )

            }

            finally {

                this.loading = false

            }

        },


        // Reset Form

        resetForm() {

            this.form = {
                course_code: '',
                course_name: '',
                course_description: '',
                course_duration: 1,
                status: 'Active'
            }

        },


        // Open Add Course Form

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


        // Add or Update Course

        async saveCourse() {

            if (this.saving) {
                return
            }

            this.successMessage = ''
            this.errorMessage = ''

            // Validate Required Fields

            if (!this.form.course_code ||
                !this.form.course_name ||
                !this.form.course_description) {

                this.errorMessage =
                    'Please fill all required fields.'

                return

            }

            // Validate Duration

            if (!Number.isInteger(this.form.course_duration) ||
                this.form.course_duration < 1) {

                this.errorMessage =
                    'Enter a valid course duration.'

                return

            }

            this.saving = true

            try {

                let response

                // Update Existing Course

                if (this.isEditing) {

                    response = await api.put(
                        `/courses/${this.editingId}`,
                        this.form
                    )

                }

                // Add New Course

                else {

                    response = await api.post(
                        '/courses',
                        this.form
                    )

                }

                this.successMessage = response.data.message

                this.closeForm()

                await this.loadCourses()

            }

            catch (error) {

                this.handleError(
                    error,
                    'Unable to save course.'
                )

            }

            finally {

                this.saving = false

            }

        },


        // Open Edit Course Form

        editCourse(course) {

            this.successMessage = ''
            this.errorMessage = ''

            this.isEditing = true
            this.editingId = course.id
            this.showForm = true

            this.form = {
                course_code: course.course_code,
                course_name: course.course_name,
                course_description: course.course_description,
                course_duration: course.course_duration,
                status: course.status
            }

        },


        // Delete Course

        async deleteCourse(course) {

            if (this.saving) {
                return
            }

            const confirmed = window.confirm(
                'Are you sure you want to delete ' +
                course.course_name + '?'
            )

            if (!confirmed) {
                return
            }

            this.successMessage = ''
            this.errorMessage = ''
            this.saving = true

            try {

                const response = await api.delete(
                    `/courses/${course.id}`
                )

                if (this.editingId === course.id) {

                    this.closeForm()

                }

                this.successMessage = response.data.message

                await this.loadCourses()

            }

            catch (error) {

                this.handleError(
                    error,
                    'Unable to delete course.'
                )

            }

            finally {

                this.saving = false

            }

        }

    }

}

</script>
