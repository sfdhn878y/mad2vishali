
<template>

    <div class="min-vh-100">

        <Navbar role="Student" />

        <div class="d-flex flex-column flex-md-row">

            <Sidebar role="Student" />

            <main class="gradex-content">

                <!-- Page Heading -->

                <div class="d-flex flex-wrap justify-content-between
                            align-items-center gap-3 mb-4">

                    <div>

                        <h2 class="gradex-page-title">
                            My Profile
                        </h2>

                        <p class="text-muted mb-0">
                            Manage your personal information
                            and account settings.
                        </p>

                    </div>

                    <button
                        class="btn btn-outline-primary"
                        :disabled="loading || saving || changingPassword"
                        @click="loadProfile"
                    >
                        Refresh Profile
                    </button>

                </div>

                <!-- Loading State -->

                <div
                    v-if="loading"
                    class="alert alert-info"
                >
                    Loading student profile...
                </div>

                <!-- Failed Request -->

                <div
                    v-else-if="loadFailed"
                    class="card gradex-card p-5 text-center"
                >

                    <h5>Unable to Load Profile</h5>

                    <p class="text-danger">
                        {{ loadError }}
                    </p>

                    <button
                        class="btn btn-gradex align-self-center"
                        @click="loadProfile"
                    >
                        Retry
                    </button>

                </div>

                <div v-else-if="profile">

                    <!-- Profile Summary -->

                    <div class="card gradex-card p-4 mb-4">

                        <div class="d-flex flex-wrap
                                    align-items-center gap-4">

                            <div class="profile-avatar">

                                {{ initials }}

                            </div>

                            <div>

                                <h3 class="mb-1">
                                    {{ profile.name }}
                                </h3>

                                <p class="text-muted mb-2">
                                    {{ profile.email }}
                                </p>

                                <span
                                    class="badge"
                                    :class="
                                        profile.is_blocked
                                            ? 'bg-danger'
                                            : 'bg-success'
                                    "
                                >

                                    {{ profile.is_blocked
                                        ? 'Blocked Student'
                                        : 'Active Student'
                                    }}

                                </span>

                            </div>

                        </div>

                    </div>

                    <!-- Account Information -->

                    <div class="card gradex-card p-4 mb-4">

                        <h5 class="mb-3">
                            Account Information
                        </h5>

                        <p class="text-muted small">

                            These account fields are protected
                            and cannot be modified.

                        </p>

                        <div class="row g-3">

                            <!-- Student ID -->

                            <div class="col-md-6">

                                <label class="form-label">
                                    Student ID
                                </label>

                                <input
                                    type="text"
                                    class="form-control protected-field"
                                    :value="'#' + profile.id"
                                    readonly
                                />

                            </div>

                            <!-- Email -->

                            <div class="col-md-6">

                                <label class="form-label">
                                    Email Address
                                </label>

                                <input
                                    type="email"
                                    class="form-control protected-field"
                                    :value="profile.email"
                                    readonly
                                />

                            </div>

                            <!-- Role -->

                            <div class="col-md-6">

                                <label class="form-label">
                                    Account Role
                                </label>

                                <input
                                    type="text"
                                    class="form-control protected-field"
                                    :value="profile.role"
                                    readonly
                                />

                            </div>

                            <!-- Account Status -->

                            <div class="col-md-6">

                                <label class="form-label">
                                    Account Status
                                </label>

                                <input
                                    type="text"
                                    class="form-control protected-field"
                                    :value="
                                        profile.is_blocked
                                            ? 'Blocked'
                                            : 'Active'
                                    "
                                    readonly
                                />

                            </div>

                        </div>

                    </div>

                    <!-- Personal Information -->

                    <div class="card gradex-card p-4 mb-4">

                        <h5 class="mb-3">
                            Personal Information
                        </h5>

                        <p class="text-muted small">

                            Update your personal and contact information.

                        </p>

                        <!-- Success Message -->

                        <div
                            v-if="profileSuccess"
                            class="alert alert-success"
                            role="status"
                        >
                            {{ profileSuccess }}
                        </div>

                        <!-- Error Message -->

                        <div
                            v-if="profileError"
                            class="alert alert-danger"
                            role="alert"
                        >
                            {{ profileError }}
                        </div>

                        <form @submit.prevent="saveProfile">

                            <div class="row g-3">

                                <!-- Full Name -->

                                <div class="col-md-6">

                                    <label
                                        for="studentName"
                                        class="form-label"
                                    >
                                        Full Name
                                    </label>

                                    <input
                                        id="studentName"
                                        type="text"
                                        class="form-control"
                                        v-model.trim="form.name"
                                        maxlength="50"
                                        required
                                        :disabled="saving || changingPassword"
                                    />

                                </div>

                                <!-- Phone Number -->

                                <div class="col-md-6">

                                    <label
                                        for="studentPhone"
                                        class="form-label"
                                    >
                                        Phone Number
                                    </label>

                                    <input
                                        id="studentPhone"
                                        type="tel"
                                        class="form-control"
                                        v-model.trim="form.phone"
                                        maxlength="10"
                                        pattern="[0-9]{10}"
                                        inputmode="numeric"
                                        placeholder="Enter 10-digit phone number"
                                        required
                                        :disabled="saving || changingPassword"
                                    />

                                    <small class="text-muted">
                                        Enter exactly 10 digits.
                                    </small>

                                </div>

                                <!-- Address -->

                                <div class="col-12">

                                    <label
                                        for="studentAddress"
                                        class="form-label"
                                    >
                                        Address
                                    </label>

                                    <textarea
                                        id="studentAddress"
                                        class="form-control"
                                        v-model.trim="form.address"
                                        rows="3"
                                        maxlength="250"
                                        required
                                        :disabled="saving || changingPassword"
                                    ></textarea>

                                    <small class="text-muted">

                                        {{ form.address.length }}/250 characters

                                    </small>

                                </div>

                                <!-- Past Experience -->

                                <div class="col-12">

                                    <label
                                        for="studentExperience"
                                        class="form-label"
                                    >
                                        Past Experience
                                    </label>

                                    <textarea
                                        id="studentExperience"
                                        class="form-control"
                                        v-model.trim="form.past_experience"
                                        rows="4"
                                        maxlength="2000"
                                        placeholder="Enter your academic background, skills or previous experience..."
                                        :disabled="saving || changingPassword"
                                    ></textarea>

                                    <small class="text-muted">

                                        Optional ·
                                        {{ form.past_experience.length }}/2000 characters

                                    </small>

                                </div>

                                <!-- Profile Buttons -->

                                <div class="col-12">

                                    <div class="d-flex flex-wrap gap-2">

                                        <button
                                            type="submit"
                                            class="btn btn-gradex"
                                            :disabled="
                                                saving ||
                                                changingPassword ||
                                                !hasProfileChanges
                                            "
                                        >

                                            {{ saving
                                                ? 'Saving...'
                                                : 'Save Changes'
                                            }}

                                        </button>

                                        <button
                                            type="button"
                                            class="btn btn-outline-secondary"
                                            :disabled="
                                                saving ||
                                                changingPassword ||
                                                !hasProfileChanges
                                            "
                                            @click="resetProfileForm"
                                        >
                                            Reset
                                        </button>

                                    </div>

                                    <small
                                        v-if="hasProfileChanges"
                                        class="text-warning d-block mt-2"
                                    >
                                        You have unsaved changes.
                                    </small>

                                </div>

                            </div>

                        </form>

                    </div>

                    <!-- Change Password -->

                    <div class="card gradex-card p-4 mb-4">

                        <h5 class="mb-3">
                            Change Password
                        </h5>

                        <p class="text-muted small">

                            Enter your current password to
                            update your account password.

                        </p>

                        <div
                            v-if="passwordError"
                            class="alert alert-danger"
                            role="alert"
                        >
                            {{ passwordError }}
                        </div>

                        <form @submit.prevent="changePassword">

                            <div class="row g-3">

                                <!-- Current Password -->

                                <div class="col-12">

                                    <label
                                        for="currentPassword"
                                        class="form-label"
                                    >
                                        Current Password
                                    </label>

                                    <input
                                        id="currentPassword"
                                        type="text"
                                        class="form-control"
                                        v-model="passwordForm.current_password"
                                        maxlength="128"
                                        placeholder="Enter current password"
                                        autocomplete="current-password"
                                        required
                                        :disabled="changingPassword || saving"
                                    />

                                </div>

                                <!-- New Password -->

                                <div class="col-md-6">

                                    <label
                                        for="newPassword"
                                        class="form-label"
                                    >
                                        New Password
                                    </label>

                                    <input
                                        id="newPassword"
                                        type="text"
                                        class="form-control"
                                        v-model="passwordForm.new_password"
                                        maxlength="128"
                                        placeholder="Enter new password"
                                        autocomplete="new-password"
                                        required
                                        :disabled="changingPassword || saving"
                                    />

                                </div>

                                <!-- Confirm New Password -->

                                <div class="col-md-6">

                                    <label
                                        for="confirmPassword"
                                        class="form-label"
                                    >
                                        Confirm New Password
                                    </label>

                                    <input
                                        id="confirmPassword"
                                        type="text"
                                        class="form-control"
                                        v-model="passwordForm.confirm_password"
                                        maxlength="128"
                                        placeholder="Confirm new password"
                                        autocomplete="new-password"
                                        required
                                        :disabled="changingPassword || saving"
                                    />

                                </div>

                                <!-- Password Match Information -->

                                <div
                                    v-if="passwordForm.confirm_password"
                                    class="col-12"
                                >

                                    <small
                                        :class="
                                            passwordsMatch
                                                ? 'text-success'
                                                : 'text-danger'
                                        "
                                    >

                                        {{ passwordsMatch
                                            ? 'Passwords match.'
                                            : 'Passwords do not match.'
                                        }}

                                    </small>

                                </div>

                                <!-- Password Buttons -->

                                <div class="col-12">

                                    <div class="d-flex flex-wrap gap-2">

                                        <button
                                            type="submit"
                                            class="btn btn-gradex"
                                            :disabled="changingPassword || saving"
                                        >

                                            {{ changingPassword
                                                ? 'Changing Password...'
                                                : 'Change Password'
                                            }}

                                        </button>

                                        <button
                                            type="button"
                                            class="btn btn-outline-secondary"
                                            :disabled="changingPassword || saving"
                                            @click="resetPasswordForm"
                                        >
                                            Clear
                                        </button>

                                    </div>

                                </div>

                            </div>

                        </form>

                        <div class="alert alert-warning mt-4 mb-0">

                            After changing your password, you
                            will be logged out and required
                            to sign in again using your new password.

                        </div>

                    </div>

                    <!-- Account Information Notice -->

                    <div class="alert alert-info">

                        Contact the administrator if you need
                        assistance with your email address,
                        account status or other protected
                        account information.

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

    name: 'StudentProfile',

    components: {

        Navbar,

        Sidebar

    },

    data() {

        return {

            // Student Profile

            profile: null,


            // Personal Information Form

            form: {

                name: '',

                phone: '',

                address: '',

                past_experience: ''

            },


            // Password Change Form

            passwordForm: {

                current_password: '',

                new_password: '',

                confirm_password: ''

            },


            // Loading States

            loading: false,

            loadFailed: false,

            saving: false,

            changingPassword: false,


            // Messages

            loadError: '',

            profileError: '',

            profileSuccess: '',

            passwordError: '',


            // Component State

            componentActive: true

        }

    },

    computed: {

        // ==================================================
        // Generate Student Initials
        // ==================================================

        initials() {

            if (!this.profile?.name) {

                return 'S'

            }

            return this.profile.name

                .trim()

                .split(/\s+/)

                .slice(0, 2)

                .map(word => word.charAt(0).toUpperCase())

                .join('')

        },


        // ==================================================
        // Detect Unsaved Profile Changes
        // ==================================================

        hasProfileChanges() {

            if (!this.profile) {

                return false

            }

            return (

                this.form.name !== (this.profile.name || '') ||

                this.form.phone !== (this.profile.phone || '') ||

                this.form.address !== (this.profile.address || '') ||

                this.form.past_experience !==
                    (this.profile.past_experience || '')

            )

        },


        // ==================================================
        // Check Password Confirmation
        // ==================================================

        passwordsMatch() {

            return (

                this.passwordForm.new_password ===

                this.passwordForm.confirm_password

            )

        }

    },

    mounted() {

        this.loadProfile()

    },

    beforeUnmount() {

        this.componentActive = false

        this.passwordForm = {

            current_password: '',

            new_password: '',

            confirm_password: ''

        }

    },

    methods: {

        // ==================================================
        // Retrieve Student Profile
        // ==================================================

        async loadProfile() {

            if (

                this.loading ||

                this.saving ||

                this.changingPassword

            ) {

                return

            }

            if (this.hasProfileChanges) {

                const confirmed = window.confirm(

                    'Refreshing will discard your unsaved changes. Continue?'

                )

                if (!confirmed) {

                    return

                }

            }

            this.loading = true

            this.loadFailed = false

            this.loadError = ''

            this.profileError = ''

            this.profileSuccess = ''

            try {

                const response = await api.get(

                    '/student/profile'

                )

                if (!this.componentActive) {

                    return

                }

                this.profile = response.data

                this.populateProfileForm()

            }

            catch (error) {

                if (!this.componentActive) {

                    return

                }

                this.loadFailed = true

                if (!this.handleAuthError(error)) {

                    this.loadError =

                        error.response?.data?.message ||

                        'Unable to retrieve student profile.'

                }

            }

            finally {

                this.loading = false

            }

        },


        // ==================================================
        // Populate Personal Information Form
        // ==================================================

        populateProfileForm() {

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


        // ==================================================
        // Reset Personal Information Form
        // ==================================================

        resetProfileForm() {

            if (this.saving || this.changingPassword) {

                return

            }

            this.populateProfileForm()

            this.profileError = ''

            this.profileSuccess = ''

        },


        // ==================================================
        // Validate Personal Information
        // ==================================================

        validateProfileForm() {

            const name = this.form.name.trim()

            const phone = this.form.phone.trim()

            const address = this.form.address.trim()

            const experience =
                this.form.past_experience.trim()

            if (!name) {

                return 'Name is required.'

            }

            if (name.length > 50) {

                return 'Name cannot exceed 50 characters.'

            }

            if (!/^[0-9]{10}$/.test(phone)) {

                return 'Phone number must contain exactly 10 digits.'

            }

            if (!address) {

                return 'Address is required.'

            }

            if (address.length > 250) {

                return 'Address cannot exceed 250 characters.'

            }

            if (experience.length > 2000) {

                return 'Past experience cannot exceed 2000 characters.'

            }

            return ''

        },


        // ==================================================
        // Save Student Profile
        // ==================================================

        async saveProfile() {

            if (

                this.saving ||

                this.changingPassword ||

                !this.hasProfileChanges

            ) {

                return

            }

            this.profileError = ''

            this.profileSuccess = ''

            const validationError =

                this.validateProfileForm()

            if (validationError) {

                this.profileError = validationError

                return

            }

            this.saving = true

            try {

                const payload = {

                    name: this.form.name.trim(),

                    phone: this.form.phone.trim(),

                    address: this.form.address.trim(),

                    past_experience:
                        this.form.past_experience.trim()

                }

                const response = await api.put(

                    '/student/profile',

                    payload

                )

                if (!this.componentActive) {

                    return

                }

                this.profile = response.data.profile

                this.populateProfileForm()

                this.profileSuccess =

                    response.data.message ||

                    'Profile updated successfully.'

            }

            catch (error) {

                if (!this.componentActive) {

                    return

                }

                if (!this.handleAuthError(error)) {

                    this.profileError =

                        error.response?.data?.message ||

                        'Unable to update student profile.'

                }

            }

            finally {

                this.saving = false

            }

        },


        // ==================================================
        // Validate Password Change Form
        // ==================================================

        validatePasswordForm() {

            const currentPassword =

                this.passwordForm.current_password

            const newPassword =

                this.passwordForm.new_password

            const confirmPassword =

                this.passwordForm.confirm_password

            if (

                !currentPassword.trim() ||

                !newPassword.trim() ||

                !confirmPassword.trim()

            ) {

                return 'All password fields are required.'

            }

            if (

                currentPassword.length > 128 ||

                newPassword.length > 128 ||

                confirmPassword.length > 128

            ) {

                return 'Password cannot exceed 128 characters.'

            }

            if (newPassword !== confirmPassword) {

                return 'New password and confirmation do not match.'

            }

            if (currentPassword === newPassword) {

                return 'New password must differ from current password.'

            }

            return ''

        },


        // ==================================================
        // Reset Password Form
        // ==================================================

        resetPasswordForm() {

            this.passwordForm = {

                current_password: '',

                new_password: '',

                confirm_password: ''

            }

            this.passwordError = ''

        },


        // ==================================================
        // Change Student Password
        // ==================================================

        async changePassword() {

            if (this.changingPassword || this.saving) {

                return

            }

            this.passwordError = ''

            const validationError =

                this.validatePasswordForm()

            if (validationError) {

                this.passwordError = validationError

                return

            }

            const confirmed = window.confirm(

                this.hasProfileChanges

                    ? 'Changing your password will log you out and discard unsaved profile changes. Continue?'

                    : 'Changing your password will log you out. Continue?'

            )

            if (!confirmed) {

                return

            }

            this.changingPassword = true

            try {

                const response = await api.put(

                    '/student/profile/password',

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

                // Clear Existing Login Session

                sessionStorage.removeItem('token')

                sessionStorage.removeItem('role')

                if (this.componentActive) {

                    window.alert(

                        response.data.message ||

                        'Password changed successfully. Please log in again.'

                    )

                }

                await this.$router.replace('/')

            }

            catch (error) {

                if (!this.componentActive) {

                    return

                }

                if (!this.handleAuthError(error)) {

                    this.passwordError =

                        error.response?.data?.message ||

                        'Unable to change password.'

                }

            }

            finally {

                this.changingPassword = false

            }

        },


        // ==================================================
        // Handle Authentication Errors
        // ==================================================

        handleAuthError(error) {

            const status = error.response?.status

            if ([401, 403, 422].includes(status)) {

                sessionStorage.removeItem('token')

                sessionStorage.removeItem('role')

                this.resetPasswordForm()

                this.$router.replace('/')

                return true

            }

            return false

        }

    }

}

</script>


<style scoped>

.profile-avatar {

    width: 85px;

    height: 85px;

    border-radius: 50%;

    background-color: #142c4c;

    color: white;

    display: flex;

    align-items: center;

    justify-content: center;

    font-size: 30px;

    font-weight: bold;

    flex-shrink: 0;

}

.protected-field {

    background-color: #f3f5f9;

    cursor: default;

}

textarea {

    resize: vertical;

}

</style>
