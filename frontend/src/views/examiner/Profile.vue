
<template>

    <div class="min-vh-100">

        <Navbar role="Examiner" />

        <div class="d-flex flex-column flex-md-row">

            <Sidebar role="Examiner" />

            <main class="gradex-content">

                <h2 class="gradex-page-title">
                    My Profile
                </h2>

                <p class="text-muted mb-4">
                    Manage your personal information and account settings.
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

                <!-- Loading State -->

                <div
                    v-if="loading"
                    class="alert alert-info"
                >
                    Loading examiner profile...
                </div>

                <!-- Loading Failure -->

                <div
                    v-if="loadFailed && !loading"
                    class="card gradex-card p-4 text-center"
                >

                    <p class="text-muted">
                        Unable to retrieve your profile.
                    </p>

                    <button
                        class="btn btn-gradex"
                        @click="loadProfile"
                    >
                        Retry
                    </button>

                </div>

                <div v-if="profile && !loading && !loadFailed">

                    <!-- Profile Overview -->

                    <div class="card gradex-card p-4 mb-4">

                        <div class="d-flex flex-wrap
                                    align-items-center gap-4">

                            <!-- Profile Avatar -->

                            <div
                                class="rounded-circle d-flex
                                       align-items-center
                                       justify-content-center
                                       text-white fw-bold"
                                style="
                                    width: 85px;
                                    height: 85px;
                                    background-color: #142c4c;
                                    font-size: 30px;
                                "
                            >
                                {{ initials }}
                            </div>

                            <!-- Profile Summary -->

                            <div class="flex-grow-1">

                                <h4 class="mb-1">
                                    {{ profile.name }}
                                </h4>

                                <p class="text-muted mb-2">

                                    {{ profile.department }}

                                    | Examiner

                                </p>

                                <p class="mb-2">
                                    {{ profile.email }}
                                </p>

                                <span
                                    class="badge"
                                    :class="profile.is_blocked
                                        ? 'bg-danger'
                                        : 'bg-success'"
                                >

                                    {{ profile.is_blocked
                                        ? 'Blocked Account'
                                        : 'Active Account' }}

                                </span>

                            </div>

                            <button
                                class="btn btn-outline-primary"
                                @click="refreshProfile"
                                :disabled="busy"
                            >
                                Refresh Profile
                            </button>

                        </div>

                    </div>

                    <!-- Personal Information -->

                    <div class="card gradex-card p-4 mb-4">

                        <h5 class="mb-2">
                            Personal Information
                        </h5>

                        <p class="text-muted small mb-4">
                            Update your personal and professional details.
                            Administrator-controlled fields are read-only.
                        </p>

                        <form @submit.prevent="updateProfile">

                            <div class="row g-3">

                                <!-- Examiner ID -->

                                <div class="col-md-6">

                                    <label class="form-label">
                                        Examiner ID
                                    </label>

                                    <input
                                        type="text"
                                        class="form-control bg-light"
                                        :value="profile.id"
                                        readonly
                                    >

                                </div>

                                <!-- Full Name -->

                                <div class="col-md-6">

                                    <label class="form-label">
                                        Full Name
                                    </label>

                                    <input
                                        type="text"
                                        class="form-control"
                                        v-model="form.name"
                                        maxlength="50"
                                        :disabled="busy"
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
                                        class="form-control bg-light"
                                        :value="profile.email"
                                        readonly
                                    >

                                    <small class="text-muted">
                                        Managed by the administrator.
                                    </small>

                                </div>

                                <!-- Department -->

                                <div class="col-md-6">

                                    <label class="form-label">
                                        Department
                                    </label>

                                    <input
                                        type="text"
                                        class="form-control bg-light"
                                        :value="profile.department"
                                        readonly
                                    >

                                    <small class="text-muted">
                                        Managed by the administrator.
                                    </small>

                                </div>

                                <!-- Phone Number -->

                                <div class="col-md-6">

                                    <label class="form-label">
                                        Phone Number
                                    </label>

                                    <input
                                        type="tel"
                                        class="form-control"
                                        v-model="form.phone"
                                        maxlength="10"
                                        pattern="[0-9]{10}"
                                        placeholder="Enter 10-digit phone number"
                                        :disabled="busy"
                                        required
                                    >

                                </div>

                                <!-- Role -->

                                <div class="col-md-6">

                                    <label class="form-label">
                                        Account Role
                                    </label>

                                    <input
                                        type="text"
                                        class="form-control bg-light"
                                        value="Examiner"
                                        readonly
                                    >

                                </div>

                                <!-- Address -->

                                <div class="col-12">

                                    <label class="form-label">
                                        Address
                                    </label>

                                    <textarea
                                        class="form-control"
                                        rows="3"
                                        v-model="form.address"
                                        maxlength="250"
                                        :disabled="busy"
                                        required
                                    ></textarea>

                                    <small class="text-muted">

                                        {{ form.address.length }}
                                        / 250 characters

                                    </small>

                                </div>

                                <!-- Past Experience -->

                                <div class="col-12">

                                    <label class="form-label">
                                        Past Experience
                                    </label>

                                    <textarea
                                        class="form-control"
                                        rows="4"
                                        v-model="form.past_experience"
                                        maxlength="2000"
                                        placeholder="Describe your professional and teaching experience..."
                                        :disabled="busy"
                                    ></textarea>

                                    <small class="text-muted">

                                        {{ form.past_experience.length }}
                                        / 2000 characters

                                    </small>

                                </div>

                            </div>

                            <!-- Unsaved Changes -->

                            <div
                                v-if="hasChanges"
                                class="alert alert-warning mt-3"
                            >
                                You have unsaved profile changes.
                            </div>

                            <!-- Profile Form Actions -->

                            <div class="d-flex flex-wrap gap-2 mt-4">

                                <button
                                    type="submit"
                                    class="btn btn-gradex"
                                    :disabled="busy || !hasChanges"
                                >

                                    {{ savingProfile
                                        ? 'Saving...'
                                        : 'Save Changes' }}

                                </button>

                                <button
                                    type="button"
                                    class="btn btn-outline-secondary"
                                    @click="resetProfileForm"
                                    :disabled="busy || !hasChanges"
                                >
                                    Reset
                                </button>

                            </div>

                        </form>

                    </div>

                    <!-- Change Password -->

                    <div class="card gradex-card p-4 mb-4">

                        <h5 class="mb-2">
                            Change Password
                        </h5>

                        <p class="text-muted small mb-4">
                            Enter your current password to update
                            your account password.
                        </p>

                        <div class="alert alert-info">

                            After changing your password successfully,
                            you will be redirected to the login page.

                        </div>

                        <div
                            v-if="passwordError"
                            class="alert alert-danger"
                        >
                            {{ passwordError }}
                        </div>

                        <form @submit.prevent="changePassword">

                            <div class="row g-3">

                                <!-- Current Password -->

                                <div class="col-md-6">

                                    <label class="form-label">
                                        Current Password
                                    </label>

                                    <input
                                        type="text"
                                        class="form-control"
                                        v-model="passwordForm.current_password"
                                        maxlength="128"
                                        autocomplete="current-password"
                                        placeholder="Enter current password"
                                        :disabled="busy"
                                        required
                                    >

                                </div>

                                <div class="col-md-6"></div>

                                <!-- New Password -->

                                <div class="col-md-6">

                                    <label class="form-label">
                                        New Password
                                    </label>

                                    <input
                                        type="text"
                                        class="form-control"
                                        v-model="passwordForm.new_password"
                                        maxlength="128"
                                        autocomplete="new-password"
                                        placeholder="Enter new password"
                                        :disabled="busy"
                                        required
                                    >

                                </div>

                                <!-- Confirm Password -->

                                <div class="col-md-6">

                                    <label class="form-label">
                                        Confirm New Password
                                    </label>

                                    <input
                                        type="text"
                                        class="form-control"
                                        v-model="passwordForm.confirm_password"
                                        maxlength="128"
                                        autocomplete="new-password"
                                        placeholder="Confirm new password"
                                        :disabled="busy"
                                        required
                                    >

                                </div>

                            </div>

                            <!-- Password Match Indicator -->

                            <div
                                v-if="passwordForm.confirm_password"
                                class="mt-3 small"
                                :class="passwordsMatch
                                    ? 'text-success'
                                    : 'text-danger'"
                            >

                                {{ passwordsMatch
                                    ? 'New passwords match.'
                                    : 'New passwords do not match.' }}

                            </div>

                            <!-- Password Form Actions -->

                            <div class="d-flex flex-wrap gap-2 mt-4">

                                <button
                                    type="submit"
                                    class="btn btn-gradex"
                                    :disabled="busy || !passwordFormValid"
                                >

                                    {{ changingPassword
                                        ? 'Changing Password...'
                                        : 'Change Password' }}

                                </button>

                                <button
                                    type="button"
                                    class="btn btn-outline-secondary"
                                    @click="resetPasswordForm"
                                    :disabled="busy"
                                >
                                    Clear
                                </button>

                            </div>

                        </form>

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

    name: 'ExaminerProfile',

    components: {
        Navbar,
        Sidebar
    },

    data() {

        return {

            profile: null,

            form: {

                name: '',

                phone: '',

                address: '',

                past_experience: ''

            },

            passwordForm: {

                current_password: '',

                new_password: '',

                confirm_password: ''

            },

            loading: false,

            loadFailed: false,

            savingProfile: false,

            changingPassword: false,

            successMessage: '',

            errorMessage: '',

            passwordError: ''

        }

    },

    computed: {

        // Generate Profile Initials

        initials() {

            if (!this.profile?.name) {

                return 'EX'

            }

            return this.profile.name

                .trim()

                .split(/\s+/)

                .filter(Boolean)

                .slice(0, 2)

                .map(word => word.charAt(0).toUpperCase())

                .join('')

        },


        // Check Whether Any Operation Is Running

        busy() {

            return (

                this.loading ||

                this.savingProfile ||

                this.changingPassword

            )

        },


        // Detect Unsaved Profile Changes

        hasChanges() {

            if (!this.profile) {

                return false

            }

            return (

                this.form.name !== this.profile.name ||

                this.form.phone !== (this.profile.phone || '') ||

                this.form.address !== (this.profile.address || '') ||

                this.form.past_experience !==
                    (this.profile.past_experience || '')

            )

        },


        // Check Password Confirmation

        passwordsMatch() {

            return (

                this.passwordForm.new_password ===

                this.passwordForm.confirm_password

            )

        },


        // Validate Password Form

        passwordFormValid() {

            const {

                current_password,

                new_password,

                confirm_password

            } = this.passwordForm

            return (

                current_password.trim() !== '' &&

                new_password.trim() !== '' &&

                confirm_password.trim() !== '' &&

                current_password.length <= 128 &&

                new_password.length <= 128 &&

                confirm_password.length <= 128 &&

                current_password !== new_password &&

                this.passwordsMatch

            )

        }

    },

    mounted() {

        this.loadProfile()

    },

    methods: {

        // Handle Authentication and API Errors

        handleError(error, defaultMessage, passwordRequest = false) {

            const status = error.response?.status

            if (

                status === 401 ||

                status === 403 ||

                status === 422

            ) {

                this.logout()

                return

            }

            const message =

                error.response?.data?.message ||

                defaultMessage

            if (passwordRequest) {

                this.passwordError = message

            }

            else {

                this.errorMessage = message

            }

        },


        // Retrieve Examiner Profile

        async loadProfile() {

            if (this.busy) {

                return

            }

            this.loading = true

            this.loadFailed = false

            this.errorMessage = ''

            try {

                const response = await api.get(

                    '/examiner/profile'

                )

                this.profile = response.data

                this.resetProfileForm()

            }

            catch (error) {

                this.profile = null

                this.loadFailed = true

                this.handleError(

                    error,

                    'Unable to retrieve examiner profile.'

                )

            }

            finally {

                this.loading = false

            }

        },


        // Restore Previously Saved Profile Information

        resetProfileForm() {

            if (!this.profile) {

                return

            }

            this.form = {

                name: this.profile.name || '',

                phone: this.profile.phone || '',

                address: this.profile.address || '',

                past_experience:
                    this.profile.past_experience || ''

            }

        },


        // Refresh Profile

        async refreshProfile() {

            if (

                this.hasChanges &&

                !window.confirm(
                    'Refresh profile? Unsaved changes will be lost.'
                )

            ) {

                return

            }

            this.successMessage = ''

            await this.loadProfile()

        },


        // Validate Personal Information

        validateProfile() {

            if (!this.form.name.trim()) {

                return 'Full name is required.'

            }

            if (this.form.name.trim().length > 50) {

                return 'Name cannot exceed 50 characters.'

            }

            if (!/^[0-9]{10}$/.test(this.form.phone.trim())) {

                return 'Phone number must contain exactly 10 digits.'

            }

            if (!this.form.address.trim()) {

                return 'Address is required.'

            }

            if (this.form.address.trim().length > 250) {

                return 'Address cannot exceed 250 characters.'

            }

            if (this.form.past_experience.trim().length > 2000) {

                return 'Past experience cannot exceed 2000 characters.'

            }

            return ''

        },


        // Update Examiner Profile

        async updateProfile() {

            if (this.busy || !this.hasChanges) {

                return

            }

            this.successMessage = ''

            this.errorMessage = ''

            const validationError = this.validateProfile()

            if (validationError) {

                this.errorMessage = validationError

                return

            }

            this.savingProfile = true

            const payload = {

                name: this.form.name.trim(),

                phone: this.form.phone.trim(),

                address: this.form.address.trim(),

                past_experience:
                    this.form.past_experience.trim()

            }

            try {

                const response = await api.put(

                    '/examiner/profile',

                    payload

                )

                this.profile = response.data.profile

                this.resetProfileForm()

                this.successMessage = response.data.message

                window.scrollTo({

                    top: 0,

                    behavior: 'smooth'

                })

            }

            catch (error) {

                this.handleError(

                    error,

                    'Unable to update examiner profile.'

                )

            }

            finally {

                this.savingProfile = false

            }

        },


        // Change Examiner Password

        async changePassword() {

            if (this.busy) {

                return

            }

            this.passwordError = ''

            this.successMessage = ''

            this.errorMessage = ''

            if (!this.passwordFormValid) {

                this.passwordError =

                    'Enter valid passwords. The new password must ' +

                    'match its confirmation and differ from the current password.'

                return

            }

            if (

                this.hasChanges &&

                !window.confirm(
                    'You have unsaved profile changes. ' +
                    'Changing your password will log you out. Continue?'
                )

            ) {

                return

            }

            const confirmed = window.confirm(

                'Are you sure you want to change your password?'

            )

            if (!confirmed) {

                return

            }

            this.changingPassword = true

            try {

                const response = await api.put(

                    '/examiner/profile/password',

                    {

                        current_password:
                            this.passwordForm.current_password,

                        new_password:
                            this.passwordForm.new_password,

                        confirm_password:
                            this.passwordForm.confirm_password

                    }

                )

                this.resetPasswordForm()

                window.alert(

                    response.data.message ||

                    'Password changed successfully. Please log in again.'

                )

                this.logout()

            }

            catch (error) {

                this.handleError(

                    error,

                    'Unable to change password.',

                    true

                )

            }

            finally {

                this.changingPassword = false

            }

        },


        // Clear Password Fields

        resetPasswordForm() {

            this.passwordForm = {

                current_password: '',

                new_password: '',

                confirm_password: ''

            }

            this.passwordError = ''

        },


        // Logout Examiner

        logout() {

            this.resetPasswordForm()

            sessionStorage.removeItem('token')

            sessionStorage.removeItem('role')

            this.$router.replace('/')

        }

    }

}

</script>
