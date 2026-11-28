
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
                    Examination Management Portal
                </h3>

                <p class="mt-3 text-white-50">
                    A unified platform for scheduling,
                    managing and evaluating examinations.
                </p>

                <hr>

                <div class="mt-3">
                    <p> Seamless examination slot booking</p>
                    <p> Structured examination evaluation</p>
                    <p> Secure role-based access</p>
                </div>

            </div>

            <!-- Right Login Section -->
            <div class="col-lg-7 d-flex align-items-center
                        justify-content-center bg-white p-4">

                <div class="gradex-auth-card">

                    <h1 class="gradex-brand text-primary d-lg-none">
                        GradeX
                    </h1>

                    <h2 class="gradex-page-title mb-2">
                        Welcome back
                    </h2>

                    <p class="text-muted mb-4">
                        Sign in to your GradeX account
                    </p>

                    <!-- Error Message -->
                    <div v-if="errorMessage"
                         class="alert alert-danger"
                         role="alert">
                        {{ errorMessage }}
                    </div>

                    <!-- Login Form -->
                    <form @submit.prevent="login">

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
                                autocomplete="email"
                                required
                            >
                        </div>

                        <!-- Password -->
                        <div class="mb-4">
                            <label for="password" class="form-label">
                                Password
                            </label>

                            <input
    id="password"
    type="text"
    class="form-control"
    v-model="password"
    placeholder="Enter your password"
    autocomplete="current-password"
    required
>
                        </div>

                        <!-- Login Button -->
                        <button
                            type="submit"
                            class="btn btn-gradex w-100 py-2"
                            :disabled="loading"
                        >
                            Sign In
                        </button>

                    </form>

                    <hr class="my-4">

                    <!-- Registration Link -->
                    <p class="text-center">
                        New student?

                        <router-link
                            to="/register"
                            class="text-decoration-none fw-semibold"
                        >
                            Create an account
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

    name: 'Login',

    data() {
        return {
            email: '',
            password: '',
            errorMessage: '',
            loading: false
        }
    },

    methods: {

        async login() {

            this.errorMessage = ''
            this.loading = true

            try {

                const response = await api.post('/login', {
                    email: this.email,
                    password: this.password
                })

                const token = response.data.token
                const role = response.data.role

                if (!token || !['admin', 'examiner', 'student'].includes(role)) {
                    this.errorMessage = 'Invalid login response.'
                    return
                }

                sessionStorage.setItem('token', token)
                sessionStorage.setItem('role', role)

                if (role === 'admin') {
                    await this.$router.push('/admin/dashboard')
                }

                else if (role === 'examiner') {
                    await this.$router.push('/examiner/dashboard')
                }

                else if (role === 'student') {
                    await this.$router.push('/student/dashboard')
                }

            } catch (error) {

                this.errorMessage =
                    error.response?.data?.message ||
                    'Login failed. Please try again.'

            } finally {

                this.loading = false

            }
        }
    }
}
</script>
