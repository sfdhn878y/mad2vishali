
<template>
    <div class="container-fluid min-vh-100">
        <div class="row min-vh-100">

            <!-- Left Branding Section -->
            <div class="col-lg-5 d-none d-lg-flex
                        flex-column justify-content-center
                        gradex-navbar p-5">

                <h1 class="display-3 fw-bold">
                    GradeX
                </h1>

                <h3 class="mt-3">
                    Begin your examination journey
                </h3>

                <p class="mt-3 text-white-50">
                    Create your student account to access
                    examinations and manage your bookings.
                </p>

                <hr>

                <div class="mt-3">
                    <p> Book examination slots</p>
                    <p> Track your examinations</p>
                    <p> Access published results</p>
                    <p> View examination history</p>
                </div>

            </div>

            <!-- Right Registration Section -->
            <div class="col-lg-7 d-flex align-items-center
                        justify-content-center bg-white p-4">

                <div class="gradex-auth-card">

                    <h1 class="gradex-brand text-primary d-lg-none">
                        GradeX
                    </h1>

                    <h2 class="gradex-page-title mb-2">
                        Create an account
                    </h2>

                    <p class="text-muted mb-4">
                        Register as a student
                    </p>

                    <!-- Error Message -->
                    <div v-if="errorMessage"
                         class="alert alert-danger"
                         role="alert">
                        {{ errorMessage }}
                    </div>

                    <!-- Success Message -->
                    <div v-if="successMessage"
                         class="alert alert-success"
                         role="status">
                        {{ successMessage }}
                    </div>

                    <!-- Registration Form -->
                    <form @submit.prevent="register">

                        <!-- Full Name -->
                        <div class="mb-3">
                            <label for="name" class="form-label">
                                Full name
                            </label>

                            <input
                                id="name"
                                type="text"
                                class="form-control"
                                v-model.trim="name"
                                placeholder="Enter your full name"
                                maxlength="50"
                                required
                            >
                        </div>

                        <!-- Email -->
                        <div class="mb-3">
                            <label for="email" class="form-label">
                                Email address
                            </label>

                            <input
                                id="email"
                                type="email"
                                class="form-control"
                                v-model.trim="email"
                                placeholder="Enter your email"
                                maxlength="100"
                                required
                            >
                        </div>

                        <!-- Phone Number -->
                        <div class="mb-3">
                            <label for="phone" class="form-label">
                                Phone number
                            </label>

                            <input
                                id="phone"
                                type="tel"
                                class="form-control"
                                v-model.trim="phone"
                                placeholder="Enter phone number"
                                pattern="[0-9]{10}"
                                maxlength="10"
                                required
                            >
                        </div>

                        <!-- Address -->
                        <div class="mb-3">
                            <label for="address" class="form-label">
                                Address
                            </label>

                            <textarea
                                id="address"
                                class="form-control"
                                v-model.trim="address"
                                placeholder="Enter your address"
                                rows="2"
                                maxlength="250"
                                required
                            ></textarea>
                        </div>

                        <!-- Password -->
                        <div class="mb-3">
                            <label for="password" class="form-label">
                                Password
                            </label>

                            <input
                                id="password"
                                type="text"
                                class="form-control"
                                v-model="password"
                                placeholder="Enter password"
                                maxlength="128"
                                autocomplete="new-password"
                                required
                            >
                        </div>

                        <!-- Confirm Password -->
                        <div class="mb-4">
                            <label for="confirmPassword"
                                   class="form-label">
                                Confirm password
                            </label>

                            <input
                                id="confirmPassword"
                                type="text"
                                class="form-control"
                                v-model="confirmPassword"
                                placeholder="Confirm your password"
                                maxlength="128"
                                autocomplete="new-password"
                                required
                            >
                        </div>

                        <!-- Register Button -->
                        <button
                            type="submit"
                            class="btn btn-gradex w-100 py-2"
                            :disabled="loading || registered"
                        >
                            Create Account
                        </button>

                    </form>

                    <hr class="my-4">

                    <!-- Login Link -->
                    <p class="text-center">
                        Already registered?

                        <router-link
                            to="/"
                            class="text-decoration-none fw-semibold"
                        >
                            Sign In
                        </router-link>
                    </p>

                    

                </div>

            </div>

        </div>
    </div>
</template>


<script>
import api from '../services/api'

export default {

    name: 'Register',

    data() {
        return {
            name: '',
            email: '',
            phone: '',
            address: '',
            password: '',
            confirmPassword: '',
            errorMessage: '',
            successMessage: '',
            loading: false,
            registered: false
        }
    },

    methods: {

        async register() {

            this.errorMessage = ''
            this.successMessage = ''

            // Validate name and address
            if (!this.name || !this.address) {
                this.errorMessage =
                    'Please enter your name and address.'
                return
            }

            // Validate phone number
            if (!/^[0-9]{10}$/.test(this.phone)) {
                this.errorMessage =
                    'Phone number must contain 10 digits.'
                return
            }

            // Validate password
            if (!this.password.trim()) {
                this.errorMessage =
                    'Please enter a password.'
                return
            }

            // Check whether passwords match
            if (this.password !== this.confirmPassword) {
                this.errorMessage =
                    'Passwords do not match.'
                return
            }

            this.loading = true

            try {

                const response = await api.post('/register', {
                    name: this.name,
                    email: this.email,
                    phone: this.phone,
                    address: this.address,
                    password: this.password
                })

                this.successMessage =
                    response.data.message ||
                    'Registration successful! Please sign in.'

                this.registered = true

                this.password = ''
                this.confirmPassword = ''

            } catch (error) {

                this.errorMessage =
                    error.response?.data?.message ||
                    'Registration failed. Please try again.'

            } finally {

                this.loading = false

            }
        }
    }
}
</script>
