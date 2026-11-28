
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
                                    placeholder="Example: CS101"
                                    maxlength="50"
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
                            >
                                {{ isEditing ? 'Update Course' : 'Save Course' }}
                            </button>

                            <button
                                type="button"
                                class="btn btn-secondary"
                                @click="closeForm"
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

                    <div class="table-responsive">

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
                                            >
                                                Edit
                                            </button>

                                            <button
                                                class="btn btn-outline-danger btn-sm"
                                                @click="deleteCourse(course)"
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

                                        No courses found.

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

export default {

    name: 'AdminCourses',

    components: {
        Navbar,
        Sidebar
    },

    data() {

        return {

            courses: [],

            nextId: 1,

            search: '',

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

    methods: {

        resetForm() {

            this.form = {
                course_code: '',
                course_name: '',
                course_description: '',
                course_duration: 1,
                status: 'Active'
            }

        },

        openAddForm() {

            this.resetForm()

            this.isEditing = false
            this.editingId = null
            this.showForm = true

            this.successMessage = ''
            this.errorMessage = ''

        },

        closeForm() {

            this.showForm = false
            this.isEditing = false
            this.editingId = null
            this.errorMessage = ''

            this.resetForm()

        },

        saveCourse() {

            this.successMessage = ''
            this.errorMessage = ''

            // Validate required fields
            if (!this.form.course_code ||
                !this.form.course_name ||
                !this.form.course_description) {

                this.errorMessage = 'Please fill all required fields.'
                return

            }

            // Validate course duration
            if (!Number.isInteger(this.form.course_duration) ||
                this.form.course_duration < 1) {

                this.errorMessage = 'Enter a valid course duration.'
                return

            }

            // Check duplicate course code
            const duplicate = this.courses.some(course =>

                course.course_code.toLowerCase() ===
                this.form.course_code.toLowerCase() &&

                course.id !== this.editingId

            )

            if (duplicate) {

                this.errorMessage = 'Course code already exists.'
                return

            }

            // Update existing course
            if (this.isEditing) {

                const index = this.courses.findIndex(
                    course => course.id === this.editingId
                )

                if (index !== -1) {

                    this.courses[index] = {
                        id: this.editingId,
                        ...this.form
                    }

                }

                this.successMessage = 'Course updated successfully.'

            }

            // Add new course
            else {

                this.courses.push({
                    id: this.nextId++,
                    ...this.form
                })

                this.successMessage = 'Course added successfully.'

            }

            this.closeForm()

        },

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

        deleteCourse(course) {

            const confirmed = window.confirm(
                'Are you sure you want to delete ' +
                course.course_name + '?'
            )

            if (!confirmed) {
                return
            }

            this.courses = this.courses.filter(
                item => item.id !== course.id
            )

            if (this.editingId === course.id) {
                this.closeForm()
            }

            this.errorMessage = ''
            this.successMessage = 'Course deleted successfully.'

        }

    }

}
</script>
