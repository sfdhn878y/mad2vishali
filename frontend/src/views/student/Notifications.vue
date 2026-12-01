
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
                            Notifications
                        </h2>

                        <p class="text-muted mb-0">
                            Stay updated with your examination
                            activities and important announcements.
                        </p>

                    </div>

                    <div class="d-flex flex-wrap gap-2">

                        <button
                            class="btn btn-outline-primary"
                            :disabled="loading || processing"
                            @click="loadNotifications"
                        >
                            Refresh
                        </button>

                        <button
                            class="btn btn-gradex"
                            :disabled="
                                loading ||
                                processing ||
                                statistics.unread_notifications === 0
                            "
                            @click="markAllAsRead"
                        >
                            Mark All as Read
                        </button>

                    </div>

                </div>

                <!-- Success Message -->

                <div
                    v-if="successMessage"
                    class="alert alert-success alert-dismissible"
                    role="status"
                >

                    {{ successMessage }}

                    <button
                        type="button"
                        class="btn-close"
                        aria-label="Close"
                        @click="successMessage = ''"
                    ></button>

                </div>

                <!-- Error Message -->

                <div
                    v-if="errorMessage"
                    class="alert alert-danger alert-dismissible"
                    role="alert"
                >

                    {{ errorMessage }}

                    <button
                        type="button"
                        class="btn-close"
                        aria-label="Close"
                        @click="errorMessage = ''"
                    ></button>

                </div>

                <!-- Statistics Cards -->

                <div class="row g-3 mb-4">

                    <div
                        v-for="stat in statisticsCards"
                        :key="stat.title"
                        class="col-12 col-sm-4"
                    >

                        <div class="card gradex-card p-4 h-100">

                            <p class="text-muted mb-2">
                                {{ stat.title }}
                            </p>

                            <h2
                                class="mb-0"
                                :class="stat.color"
                            >
                                {{ stat.value }}
                            </h2>

                        </div>

                    </div>

                </div>

                <!-- Search and Filters -->

                <div class="card gradex-card p-4 mb-4">

                    <h5 class="mb-3">
                        Search and Filter Notifications
                    </h5>

                    <form @submit.prevent="loadNotifications">

                        <div class="row g-3">

                            <div class="col-md-8">

                                <label
                                    for="notificationSearch"
                                    class="form-label"
                                >
                                    Search Notifications
                                </label>

                                <input
                                    id="notificationSearch"
                                    type="text"
                                    class="form-control"
                                    v-model.trim="search"
                                    placeholder="Search notification messages..."
                                    :disabled="loading || processing"
                                />

                            </div>

                            <div class="col-md-4">

                                <label
                                    for="notificationStatus"
                                    class="form-label"
                                >
                                    Notification Status
                                </label>

                                <select
                                    id="notificationStatus"
                                    class="form-select"
                                    v-model="statusFilter"
                                    :disabled="loading || processing"
                                >

                                    <option value="all">
                                        All Notifications
                                    </option>

                                    <option value="unread">
                                        Unread Notifications
                                    </option>

                                    <option value="read">
                                        Read Notifications
                                    </option>

                                </select>

                            </div>

                            <div class="col-12">

                                <div class="d-flex flex-wrap gap-2">

                                    <button
                                        type="submit"
                                        class="btn btn-gradex"
                                        :disabled="loading || processing"
                                    >
                                        Apply Filters
                                    </button>

                                    <button
                                        type="button"
                                        class="btn btn-outline-secondary"
                                        :disabled="loading || processing"
                                        @click="resetFilters"
                                    >
                                        Reset Filters
                                    </button>

                                </div>

                            </div>

                        </div>

                    </form>

                </div>

                <!-- Quick Filters -->

                <div class="d-flex flex-wrap gap-2 mb-4">

                    <button
                        v-for="filter in quickFilters"
                        :key="filter.value"
                        class="btn"
                        :class="
                            statusFilter === filter.value
                                ? 'btn-gradex'
                                : 'btn-outline-secondary'
                        "
                        :disabled="loading || processing"
                        @click="changeFilter(filter.value)"
                    >

                        {{ filter.label }}

                        ({{ filter.count }})

                    </button>

                </div>

                <!-- Notification List Heading -->

                <div class="d-flex flex-wrap justify-content-between
                            align-items-center gap-2 mb-3">

                    <h5 class="mb-0">
                        Your Notifications
                    </h5>

                    <small class="text-muted">

                        Showing {{ matchingNotifications }}
                        notification(s)

                    </small>

                </div>

                <!-- Loading State -->

                <div
                    v-if="loading"
                    class="alert alert-info"
                    role="status"
                >
                    Loading notifications...
                </div>

                <!-- Failed Request -->

                <div
                    v-else-if="loadFailed"
                    class="card gradex-card p-5 text-center"
                >

                    <h5>Unable to Load Notifications</h5>

                    <p class="text-muted">
                        Please try again.
                    </p>

                    <button
                        class="btn btn-gradex align-self-center"
                        @click="loadNotifications"
                    >
                        Retry
                    </button>

                </div>

                <!-- Empty Notification List -->

                <div
                    v-else-if="notifications.length === 0"
                    class="card gradex-card p-5 text-center mb-4"
                >

                    <h5>
                        {{ emptyStateTitle }}
                    </h5>

                    <p class="text-muted">

                        {{ emptyStateMessage }}

                    </p>

                    <button
                        v-if="search || statusFilter !== 'all'"
                        class="btn btn-outline-secondary align-self-center"
                        @click="resetFilters"
                    >
                        Clear Filters
                    </button>

                </div>

                <!-- Notification Cards -->

                <div v-else>

                    <div
                        v-for="notification in notifications"
                        :key="notification.id"
                        class="card gradex-card mb-3 notification-card"
                        :class="{
                            'notification-unread':
                                !notification.is_read
                        }"
                    >

                        <div class="card-body p-4">

                            <div class="d-flex flex-wrap
                                        justify-content-between
                                        align-items-start gap-2 mb-3">

                                <div class="d-flex align-items-center gap-2">

                                    <span
                                        v-if="!notification.is_read"
                                        class="unread-indicator"
                                        aria-hidden="true"
                                    ></span>

                                    <h6 class="mb-0">

                                        {{ notification.is_read
                                            ? 'Notification'
                                            : 'New Notification'
                                        }}

                                    </h6>

                                </div>

                                <span
                                    class="badge"
                                    :class="
                                        notification.is_read
                                            ? 'bg-secondary'
                                            : 'bg-primary'
                                    "
                                >

                                    {{ notification.is_read
                                        ? 'Read'
                                        : 'Unread'
                                    }}

                                </span>

                            </div>

                            <!-- Notification Message -->

                            <p
                                class="notification-message mb-3"
                                :class="{
                                    'fw-semibold':
                                        !notification.is_read
                                }"
                            >

                                {{ notification.message }}

                            </p>

                            <!-- Notification Timestamp -->

                            <small class="text-muted d-block mb-3">

                                {{ formatUtcDateTime(
                                    notification.created_at
                                ) }}

                                IST

                            </small>

                            <!-- Notification Actions -->

                            <div class="d-flex flex-wrap
                                        justify-content-end gap-2">

                                <button
                                    v-if="!notification.is_read"
                                    class="btn btn-outline-primary btn-sm"
                                    :disabled="processing"
                                    @click="markAsRead(notification)"
                                >

                                    {{ processingAction === 'read' &&
                                       processingId === notification.id
                                        ? 'Updating...'
                                        : 'Mark as Read'
                                    }}

                                </button>

                                <button
                                    class="btn btn-outline-danger btn-sm"
                                    :disabled="processing"
                                    @click="openDeleteModal(notification)"
                                >
                                    Delete
                                </button>

                            </div>

                        </div>

                    </div>

                </div>

                <!-- Information -->

                <div class="alert alert-info mt-4">

                    Notifications keep you informed about
                    examination bookings, cancellations,
                    reminders, result publication and
                    background export activities.

                    Deleting a notification does not delete
                    its associated examination or booking.

                </div>

                <!-- Delete Confirmation Modal -->

                <div
                    v-if="showDeleteModal"
                    class="modal d-block"
                    role="dialog"
                    aria-modal="true"
                    aria-labelledby="deleteNotificationTitle"
                    tabindex="-1"
                    style="background: rgba(0, 0, 0, 0.5);"
                    @click.self="closeDeleteModal"
                    @keydown.esc="closeDeleteModal"
                >

                    <div class="modal-dialog modal-dialog-centered">

                        <div class="modal-content">

                            <!-- Modal Header -->

                            <div class="modal-header">

                                <h5
                                    id="deleteNotificationTitle"
                                    class="modal-title"
                                >
                                    Delete Notification
                                </h5>

                                <button
                                    type="button"
                                    class="btn-close"
                                    aria-label="Close"
                                    :disabled="processing"
                                    @click="closeDeleteModal"
                                ></button>

                            </div>

                            <!-- Modal Body -->

                            <div class="modal-body">

                                <div
                                    v-if="deleteError"
                                    class="alert alert-danger"
                                >
                                    {{ deleteError }}
                                </div>

                                <p>

                                    Are you sure you want to
                                    delete this notification?

                                </p>

                                <div
                                    v-if="selectedNotification"
                                    class="bg-light rounded p-3 mb-3"
                                >

                                    <p class="notification-message mb-2">

                                        {{ selectedNotification.message }}

                                    </p>

                                    <small class="text-muted">

                                        {{ formatUtcDateTime(
                                            selectedNotification.created_at
                                        ) }}

                                        IST

                                    </small>

                                </div>

                                <p class="text-danger small mb-0">

                                    This action cannot be undone.

                                </p>

                            </div>

                            <!-- Modal Footer -->

                            <div class="modal-footer">

                                <button
                                    class="btn btn-secondary"
                                    :disabled="processing"
                                    @click="closeDeleteModal"
                                >
                                    Cancel
                                </button>

                                <button
                                    class="btn btn-danger"
                                    :disabled="
                                        processing ||
                                        !selectedNotification
                                    "
                                    @click="confirmDelete"
                                >

                                    {{ processingAction === 'delete'
                                        ? 'Deleting...'
                                        : 'Delete Notification'
                                    }}

                                </button>

                            </div>

                        </div>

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

    name: 'StudentNotifications',

    components: {

        Navbar,

        Sidebar

    },

    data() {

        return {

            // Notification Information

            notifications: [],

            matchingNotifications: 0,

            statistics: {

                total_notifications: 0,

                read_notifications: 0,

                unread_notifications: 0

            },


            // Search and Filter

            search: '',

            statusFilter: 'all',


            // Loading and Processing States

            loading: false,

            loadFailed: false,

            processing: false,

            processingId: null,

            processingAction: '',


            // Messages

            successMessage: '',

            errorMessage: '',


            // Delete Confirmation

            showDeleteModal: false,

            selectedNotification: null,

            deleteError: '',


            // Request Tracking

            requestId: 0,

            componentActive: true

        }

    },

    computed: {

        // ==================================================
        // Notification Statistics Cards
        // ==================================================

        statisticsCards() {

            return [

                {

                    title: 'Total Notifications',

                    value:
                        this.statistics.total_notifications,

                    color: 'text-dark'

                },

                {

                    title: 'Unread Notifications',

                    value:
                        this.statistics.unread_notifications,

                    color: 'text-primary'

                },

                {

                    title: 'Read Notifications',

                    value:
                        this.statistics.read_notifications,

                    color: 'text-success'

                }

            ]

        },


        // ==================================================
        // Quick Filter Buttons
        // ==================================================

        quickFilters() {

            return [

                {

                    label: 'All',

                    value: 'all',

                    count:
                        this.statistics.total_notifications

                },

                {

                    label: 'Unread',

                    value: 'unread',

                    count:
                        this.statistics.unread_notifications

                },

                {

                    label: 'Read',

                    value: 'read',

                    count:
                        this.statistics.read_notifications

                }

            ]

        },


        // ==================================================
        // Empty State Title
        // ==================================================

        emptyStateTitle() {

            if (this.search) {

                return 'No Matching Notifications'

            }

            if (this.statusFilter === 'unread') {

                return 'You Are All Caught Up!'

            }

            if (this.statusFilter === 'read') {

                return 'No Read Notifications'

            }

            return 'No Notifications Yet'

        },


        // ==================================================
        // Empty State Message
        // ==================================================

        emptyStateMessage() {

            if (this.search) {

                return 'No notifications match your search.'

            }

            if (this.statusFilter === 'unread') {

                return 'You have no unread notifications.'

            }

            if (this.statusFilter === 'read') {

                return 'Your read notifications will appear here.'

            }

            return (

                'Notifications about your examination ' +

                'activities will appear here.'

            )

        }

    },

    mounted() {

        this.loadNotifications()

    },

    beforeUnmount() {

        this.componentActive = false

        this.requestId++

    },

    methods: {

        // ==================================================
        // Retrieve Student Notifications
        // ==================================================

        async loadNotifications() {

            if (this.loading || !this.componentActive) {

                return

            }

            const currentRequestId = ++this.requestId

            this.loading = true

            this.loadFailed = false

            this.errorMessage = ''

            const params = {

                status: this.statusFilter

            }

            if (this.search) {

                params.search = this.search

            }

            try {

                const response = await api.get(

                    '/student/notifications',

                    { params }

                )

                if (

                    !this.componentActive ||

                    currentRequestId !== this.requestId

                ) {

                    return

                }

                const data = response.data

                this.notifications = data.notifications || []

                this.matchingNotifications =

                    data.matching_notifications ??

                    this.notifications.length

                this.updateStatistics(data.statistics)

            }

            catch (error) {

                if (

                    !this.componentActive ||

                    currentRequestId !== this.requestId

                ) {

                    return

                }

                this.loadFailed = true

                this.notifications = []

                this.matchingNotifications = 0

                if (!this.handleAuthError(error)) {

                    this.errorMessage =

                        error.response?.data?.message ||

                        'Unable to retrieve notifications.'

                }

            }

            finally {

                if (currentRequestId === this.requestId) {

                    this.loading = false

                }

            }

        },


        // ==================================================
        // Update Notification Statistics
        // ==================================================

        updateStatistics(statistics) {

            if (!statistics) {

                return

            }

            this.statistics = {

                total_notifications:

                    statistics.total_notifications ?? 0,

                read_notifications:

                    statistics.read_notifications ?? 0,

                unread_notifications:

                    statistics.unread_notifications ?? 0

            }

        },


        // ==================================================
        // Change Quick Filter
        // ==================================================

        async changeFilter(status) {

            if (this.loading || this.processing) {

                return

            }

            this.statusFilter = status

            this.successMessage = ''

            await this.loadNotifications()

        },


        // ==================================================
        // Reset Filters
        // ==================================================

        async resetFilters() {

            if (this.loading || this.processing) {

                return

            }

            this.search = ''

            this.statusFilter = 'all'

            this.successMessage = ''

            await this.loadNotifications()

        },


        // ==================================================
        // Mark Individual Notification as Read
        // ==================================================

        async markAsRead(notification) {

            if (

                this.processing ||

                this.loading ||

                notification.is_read

            ) {

                return

            }

            this.processing = true

            this.processingId = notification.id

            this.processingAction = 'read'

            this.successMessage = ''

            this.errorMessage = ''

            try {

                const response = await api.patch(

                    `/student/notifications/${notification.id}/read`

                )

                if (!this.componentActive) {

                    return

                }

                this.updateStatistics(

                    response.data.statistics

                )

                this.successMessage =

                    response.data.message ||

                    'Notification marked as read successfully.'

                await this.loadNotifications()

            }

            catch (error) {

                if (!this.componentActive) {

                    return

                }

                if (!this.handleAuthError(error)) {

                    if (error.response?.status === 404) {

                        await this.loadNotifications()

                    }

                    this.errorMessage =

                        error.response?.data?.message ||

                        'Unable to mark notification as read.'

                }

            }

            finally {

                this.processing = false

                this.processingId = null

                this.processingAction = ''

            }

        },


        // ==================================================
        // Mark All Notifications as Read
        // ==================================================

        async markAllAsRead() {

            if (

                this.processing ||

                this.loading ||

                this.statistics.unread_notifications === 0

            ) {

                return

            }

            this.processing = true

            this.processingAction = 'read-all'

            this.successMessage = ''

            this.errorMessage = ''

            try {

                const response = await api.patch(

                    '/student/notifications/read-all'

                )

                if (!this.componentActive) {

                    return

                }

                this.updateStatistics(

                    response.data.statistics

                )

                this.successMessage =

                    response.data.message ||

                    'All notifications marked as read.'

                await this.loadNotifications()

            }

            catch (error) {

                if (!this.componentActive) {

                    return

                }

                if (!this.handleAuthError(error)) {

                    this.errorMessage =

                        error.response?.data?.message ||

                        'Unable to update notifications.'

                }

            }

            finally {

                this.processing = false

                this.processingAction = ''

            }

        },


        // ==================================================
        // Open Delete Confirmation Modal
        // ==================================================

        openDeleteModal(notification) {

            if (this.processing || this.loading) {

                return

            }

            this.selectedNotification = notification

            this.deleteError = ''

            this.showDeleteModal = true

            this.$nextTick(() => {

                const modal = this.$el.querySelector(

                    '[aria-labelledby="deleteNotificationTitle"]'

                )

                modal?.focus()

            })

        },


        // ==================================================
        // Close Delete Confirmation Modal
        // ==================================================

        closeDeleteModal() {

            if (this.processing) {

                return

            }

            this.showDeleteModal = false

            this.selectedNotification = null

            this.deleteError = ''

        },


        // ==================================================
        // Delete Selected Notification
        // ==================================================

        async confirmDelete() {

            if (

                this.processing ||

                !this.selectedNotification

            ) {

                return

            }

            const notificationId =

                this.selectedNotification.id

            this.processing = true

            this.processingId = notificationId

            this.processingAction = 'delete'

            this.deleteError = ''

            this.successMessage = ''

            this.errorMessage = ''

            try {

                const response = await api.delete(

                    `/student/notifications/${notificationId}`

                )

                if (!this.componentActive) {

                    return

                }

                this.updateStatistics(

                    response.data.statistics

                )

                this.showDeleteModal = false

                this.selectedNotification = null

                this.successMessage =

                    response.data.message ||

                    'Notification deleted successfully.'

                await this.loadNotifications()

            }

            catch (error) {

                if (!this.componentActive) {

                    return

                }

                if (!this.handleAuthError(error)) {

                    if (error.response?.status === 404) {

                        this.showDeleteModal = false

                        this.selectedNotification = null

                        await this.loadNotifications()

                        this.errorMessage =

                            'This notification no longer exists.'

                    }

                    else {

                        this.deleteError =

                            error.response?.data?.message ||

                            'Unable to delete notification.'

                    }

                }

            }

            finally {

                this.processing = false

                this.processingId = null

                this.processingAction = ''

            }

        },


        // ==================================================
        // Convert UTC Timestamp to IST
        // ==================================================

        formatUtcDateTime(value) {

            if (!value) {

                return 'Date unavailable'

            }

            const timestampValue = String(value)

            const hasTimezone =

                /(?:Z|[+-]\d{2}:\d{2})$/i.test(timestampValue)

            const timestamp = new Date(

                hasTimezone

                    ? timestampValue

                    : timestampValue + 'Z'

            )

            if (Number.isNaN(timestamp.getTime())) {

                return 'Date unavailable'

            }

            return new Intl.DateTimeFormat(

                'en-IN',

                {

                    timeZone: 'Asia/Kolkata',

                    day: '2-digit',

                    month: 'short',

                    year: 'numeric',

                    hour: '2-digit',

                    minute: '2-digit',

                    hour12: true

                }

            ).format(timestamp)

        },


        // ==================================================
        // Handle Authentication Errors
        // ==================================================

        handleAuthError(error) {

            const status = error.response?.status

            if ([401, 403, 422].includes(status)) {

                sessionStorage.removeItem('token')

                sessionStorage.removeItem('role')

                this.$router.replace('/')

                return true

            }

            return false

        }

    }

}

</script>


<style scoped>

.notification-card {

    border-left: 4px solid transparent;

    transition: background-color 0.2s ease;

}

.notification-unread {

    background-color: #eef4ff;

    border-left: 4px solid #2563eb;

}

.unread-indicator {

    display: inline-block;

    width: 10px;

    height: 10px;

    border-radius: 50%;

    background-color: #2563eb;

    flex-shrink: 0;

}

.notification-message {

    white-space: pre-wrap;

    overflow-wrap: anywhere;

    line-height: 1.6;

}

</style>
