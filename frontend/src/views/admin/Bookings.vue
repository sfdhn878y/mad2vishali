
<template>

    <div class="min-vh-100">

        <Navbar role="Admin" />

        <div class="d-flex flex-column flex-md-row">

            <Sidebar role="Admin" />

            <main class="gradex-content">

                <!-- Page Heading -->

                <div class="d-flex flex-wrap justify-content-between
                            align-items-center gap-3 mb-4">

                    <div>

                        <h2 class="gradex-page-title">
                            Booking Management
                        </h2>

                        <p class="text-muted mb-0">
                            Monitor and manage student examination bookings.
                        </p>

                    </div>

                    <button
                        class="btn btn-outline-primary"
                        :disabled="loading || processing"
                        @click="loadPage"
                    >
                        Refresh
                    </button>

                </div>


                <!-- Success Message -->

                <div
                    v-if="successMessage"
                    class="alert alert-success alert-dismissible"
                >

                    {{ successMessage }}

                    <button
                        class="btn-close"
                        aria-label="Close"
                        @click="successMessage = ''"
                    ></button>

                </div>


                <!-- Error Message -->

                <div
                    v-if="errorMessage"
                    class="alert alert-danger alert-dismissible"
                >

                    {{ errorMessage }}

                    <button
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
                        class="col-6 col-lg-4 col-xl-2"
                    >

                        <div class="card gradex-card p-3 h-100">

                            <p class="text-muted small mb-2">
                                {{ stat.title }}
                            </p>

                            <h3 :class="stat.color" class="mb-0">
                                {{ stat.value }}
                            </h3>

                        </div>

                    </div>

                </div>


                <!-- Booking Summary -->

                <div class="card gradex-card p-4 mb-4">

                    <h5 class="mb-3">
                        Booking Overview
                    </h5>

                    <div class="row g-3">

                        <div
                            v-for="item in bookingOverview"
                            :key="item.title"
                            class="col-6 col-md-4 col-xl-2"
                        >

                            <small class="text-muted">
                                {{ item.title }}
                            </small>

                            <h4 :class="item.color" class="mt-1">
                                {{ item.value }}
                            </h4>

                        </div>

                    </div>

                    <div class="progress mt-3" style="height: 14px">

                        <div
                            class="progress-bar bg-primary"
                            :style="{
                                width: bookingPercentage(
                                    statistics.active_bookings
                                )
                            }"
                        ></div>

                        <div
                            class="progress-bar bg-success"
                            :style="{
                                width: bookingPercentage(
                                    statistics.completed_bookings
                                )
                            }"
                        ></div>

                        <div
                            class="progress-bar bg-danger"
                            :style="{
                                width: bookingPercentage(
                                    statistics.cancelled_bookings
                                )
                            }"
                        ></div>

                    </div>

                    <div class="d-flex flex-wrap gap-3 mt-3 small">

                        <span class="text-primary">
                            ● Active
                        </span>

                        <span class="text-success">
                            ● Completed
                        </span>

                        <span class="text-danger">
                            ● Cancelled
                        </span>

                    </div>

                </div>


                <!-- Search and Filters -->

                <div class="card gradex-card p-4 mb-4">

                    <h5 class="mb-3">
                        Search and Filter Bookings
                    </h5>

                    <form @submit.prevent="loadBookings">

                        <fieldset :disabled="loading || processing">

                            <div class="row g-3">

                                <div class="col-12">

                                    <label class="form-label" for="search">
                                        Search
                                    </label>

                                    <input
                                        id="search"
                                        type="text"
                                        class="form-control"
                                        v-model.trim="filters.search"
                                        placeholder="Search student, email, examination, course or examiner..."
                                    />

                                </div>


                                <!-- Examination Filter -->

                                <div class="col-md-6 col-xl-3">

                                    <label class="form-label" for="examFilter">
                                        Examination
                                    </label>

                                    <select
                                        id="examFilter"
                                        class="form-select"
                                        v-model="filters.exam_id"
                                    >

                                        <option value="">
                                            All Examinations
                                        </option>

                                        <option
                                            v-for="exam in filterOptions.examinations"
                                            :key="exam.id"
                                            :value="exam.id"
                                        >
                                            {{ exam.exam_name }}
                                        </option>

                                    </select>

                                </div>


                                <!-- Examiner Filter -->

                                <div class="col-md-6 col-xl-3">

                                    <label class="form-label" for="examinerFilter">
                                        Examiner
                                    </label>

                                    <select
                                        id="examinerFilter"
                                        class="form-select"
                                        v-model="filters.examiner_id"
                                    >

                                        <option value="">
                                            All Examiners
                                        </option>

                                        <option
                                            v-for="examiner in filterOptions.examiners"
                                            :key="examiner.id"
                                            :value="examiner.id"
                                        >
                                            {{ examiner.name }}
                                        </option>

                                    </select>

                                </div>


                                <!-- Booking Status Filter -->

                                <div class="col-md-6 col-xl-3">

                                    <label class="form-label" for="bookingFilter">
                                        Booking Status
                                    </label>

                                    <select
                                        id="bookingFilter"
                                        class="form-select"
                                        v-model="filters.booking_status"
                                    >

                                        <option value="">
                                            All Booking Statuses
                                        </option>

                                        <option
                                            v-for="status in filterOptions.booking_statuses"
                                            :key="status"
                                            :value="status"
                                        >
                                            {{ status }}
                                        </option>

                                    </select>

                                </div>


                                <!-- Schedule Status Filter -->

                                <div class="col-md-6 col-xl-3">

                                    <label class="form-label" for="scheduleFilter">
                                        Schedule Status
                                    </label>

                                    <select
                                        id="scheduleFilter"
                                        class="form-select"
                                        v-model="filters.schedule_status"
                                    >

                                        <option value="">
                                            All Schedule Statuses
                                        </option>

                                        <option
                                            v-for="status in filterOptions.schedule_statuses"
                                            :key="status"
                                            :value="status"
                                        >
                                            {{ status }}
                                        </option>

                                    </select>

                                </div>

                                <div class="col-12 d-flex flex-wrap gap-2">

                                    <button
                                        type="submit"
                                        class="btn btn-gradex"
                                    >
                                        Apply Filters
                                    </button>

                                    <button
                                        type="button"
                                        class="btn btn-outline-secondary"
                                        @click="resetFilters"
                                    >
                                        Reset Filters
                                    </button>

                                </div>

                            </div>

                        </fieldset>

                    </form>

                </div>


                <!-- Booking List -->

                <div class="d-flex justify-content-between
                            align-items-center mb-3">

                    <h5 class="mb-0">
                        Student Bookings
                    </h5>

                    <small class="text-muted">
                        Showing {{ matchingBookings }} booking(s)
                    </small>

                </div>


                <!-- Loading State -->

                <div v-if="loading" class="alert alert-info">

                    Loading student bookings...

                </div>


                <!-- Failed Request -->

                <div
                    v-else-if="loadFailed"
                    class="card gradex-card p-5 text-center"
                >

                    <h5>Unable to Load Bookings</h5>

                    <button
                        class="btn btn-gradex align-self-center mt-3"
                        @click="loadPage"
                    >
                        Retry
                    </button>

                </div>


                <!-- Empty State -->

                <div
                    v-else-if="bookings.length === 0"
                    class="card gradex-card p-5 text-center"
                >

                    <h5>No Bookings Found</h5>

                    <p class="text-muted">

                        Students have not booked any examinations,
                        or no bookings match your selected filters.

                    </p>

                    <button
                        class="btn btn-outline-secondary align-self-center"
                        @click="resetFilters"
                    >
                        Clear Filters
                    </button>

                </div>


                <!-- Booking Table -->

                <div v-else class="card gradex-card p-3">

                    <div class="table-responsive">

                        <table class="table table-hover
                                      gradex-table align-middle mb-0">

                            <thead>

                                <tr>

                                    <th>ID</th>

                                    <th>Student</th>

                                    <th>Examination</th>

                                    <th>Examiner</th>

                                    <th>Schedule (IST)</th>

                                    <th>Booking Status</th>

                                    <th>Evaluation</th>

                                    <th>Actions</th>

                                </tr>

                            </thead>

                            <tbody>

                                <tr
                                    v-for="booking in bookings"
                                    :key="booking.id"
                                >

                                    <td>
                                        #{{ booking.id }}
                                    </td>

                                    <td>

                                        <div class="fw-semibold">
                                            {{ booking.student_name }}
                                        </div>

                                        <small class="text-muted">
                                            {{ booking.student_email }}
                                        </small>

                                        <div
                                            v-if="booking.student_is_blocked"
                                            class="small text-danger"
                                        >
                                            Blocked Account
                                        </div>

                                    </td>

                                    <td>

                                        <div class="fw-semibold">
                                            {{ booking.exam_name }}
                                        </div>

                                        <small class="text-muted">

                                            {{ booking.course_code }}
                                            -
                                            {{ booking.course_name }}

                                        </small>

                                    </td>

                                    <td>

                                        {{ booking.examiner_name }}

                                        <div
                                            v-if="isReassigned(booking)"
                                            class="small text-primary"
                                        >
                                            Reassigned
                                        </div>

                                    </td>

                                    <td class="schedule-cell">

                                        <div>
                                            {{ formatDate(booking.slot_date) }}
                                        </div>

                                        <small class="text-muted">

                                            {{ formatTime(booking.slot_time) }}
                                            -
                                            {{ formatTime(booking.end_time) }}

                                        </small>

                                        <div class="small mt-1">
                                            {{ booking.schedule_status }}
                                        </div>

                                    </td>

                                    <td>

                                        <span
                                            class="badge"
                                            :class="statusClass(
                                                booking.booking_status
                                            )"
                                        >
                                            {{ booking.booking_status }}
                                        </span>

                                    </td>

                                    <td>

                                        <span
                                            class="badge"
                                            :class="statusClass(
                                                booking.evaluation_status
                                            )"
                                        >
                                            {{ booking.evaluation_status }}
                                        </span>

                                    </td>

                                    <td>

                                        <div class="d-flex flex-wrap
                                                    gap-1 action-buttons">

                                            <button
                                                class="btn btn-outline-primary btn-sm"
                                                :disabled="processing"
                                                @click="openDetails(booking.id)"
                                            >
                                                Details
                                            </button>

                                            <button
                                                class="btn btn-outline-warning btn-sm"
                                                :disabled="
                                                    processing ||
                                                    !booking.can_reschedule
                                                "
                                                :title="booking.modification_message"
                                                @click="openAction(
                                                    booking,
                                                    'reschedule'
                                                )"
                                            >
                                                Reschedule
                                            </button>

                                            <button
                                                class="btn btn-outline-secondary btn-sm"
                                                :disabled="
                                                    processing ||
                                                    !booking.can_reassign
                                                "
                                                :title="booking.modification_message"
                                                @click="openAction(
                                                    booking,
                                                    'reassign'
                                                )"
                                            >
                                                Reassign
                                            </button>

                                            <button
                                                class="btn btn-outline-danger btn-sm"
                                                :disabled="
                                                    processing ||
                                                    !booking.can_cancel
                                                "
                                                :title="booking.cancellation_message"
                                                @click="openAction(
                                                    booking,
                                                    'cancel'
                                                )"
                                            >
                                                Cancel
                                            </button>

                                        </div>

                                    </td>

                                </tr>

                            </tbody>

                        </table>

                    </div>

                </div>


                <!-- Booking Details Modal -->

                <div
                    v-if="showDetailsModal"
                    class="modal d-block modal-backdrop-custom"
                    role="dialog"
                    aria-modal="true"
                    aria-labelledby="bookingDetailsTitle"
                    tabindex="-1"
                    @click.self="closeDetails"
                    @keydown.esc="closeDetails"
                >

                    <div class="modal-dialog modal-lg
                                modal-dialog-centered
                                modal-dialog-scrollable">

                        <div class="modal-content">

                            <div class="modal-header">

                                <h5
                                    id="bookingDetailsTitle"
                                    class="modal-title"
                                >
                                    Booking Details
                                </h5>

                                <button
                                    class="btn-close"
                                    aria-label="Close"
                                    @click="closeDetails"
                                ></button>

                            </div>

                            <div class="modal-body">

                                <div
                                    v-if="detailsLoading"
                                    class="alert alert-info"
                                >
                                    Loading booking details...
                                </div>

                                <div
                                    v-else-if="detailsError"
                                    class="alert alert-danger"
                                >
                                    {{ detailsError }}
                                </div>

                                <div v-else-if="selectedBooking">

                                    <h4>
                                        {{ selectedBooking.exam_name }}
                                    </h4>

                                    <p class="text-muted">
                                        Booking #{{ selectedBooking.id }}
                                    </p>

                                    <div class="row g-3">

                                        <!-- Student Details -->

                                        <div class="col-md-6">

                                            <div class="detail-panel">

                                                <h6>Student Information</h6>

                                                <p>
                                                    <strong>Student ID:</strong>
                                                    {{ selectedBooking.student_id }}
                                                </p>

                                                <p>
                                                    <strong>Name:</strong>
                                                    {{ selectedBooking.student_name }}
                                                </p>

                                                <p>
                                                    <strong>Email:</strong>
                                                    {{ selectedBooking.student_email }}
                                                </p>

                                                <p>
                                                    <strong>Phone:</strong>
                                                    {{ selectedBooking.student_phone || '-' }}
                                                </p>

                                                <p class="mb-0">

                                                    <strong>Account Status:</strong>

                                                    {{ selectedBooking.student_is_blocked
                                                        ? 'Blocked'
                                                        : 'Active'
                                                    }}

                                                </p>

                                            </div>

                                        </div>


                                        <!-- Examination Details -->

                                        <div class="col-md-6">

                                            <div class="detail-panel">

                                                <h6>Examination Information</h6>

                                                <p>
                                                    <strong>Examination:</strong>
                                                    {{ selectedBooking.exam_name }}
                                                </p>

                                                <p>
                                                    <strong>Course:</strong>
                                                    {{ selectedBooking.course_name }}
                                                </p>

                                                <p>
                                                    <strong>Exam Type:</strong>
                                                    {{ selectedBooking.exam_type }}
                                                </p>

                                                <p>
                                                    <strong>Duration:</strong>
                                                    {{ selectedBooking.duration }}
                                                    minutes
                                                </p>

                                                <p class="mb-0">
                                                    <strong>Maximum Marks:</strong>
                                                    {{ selectedBooking.max_marks }}
                                                </p>

                                            </div>

                                        </div>


                                        <!-- Schedule Details -->

                                        <div class="col-md-6">

                                            <div class="detail-panel">

                                                <h6>Schedule Information</h6>

                                                <p>
                                                    <strong>Slot ID:</strong>
                                                    {{ selectedBooking.slot_id }}
                                                </p>

                                                <p>

                                                    <strong>Date:</strong>

                                                    {{ formatDate(
                                                        selectedBooking.slot_date
                                                    ) }}

                                                </p>

                                                <p>

                                                    <strong>Time:</strong>

                                                    {{ formatTime(
                                                        selectedBooking.slot_time
                                                    ) }}

                                                    -

                                                    {{ formatTime(
                                                        selectedBooking.end_time
                                                    ) }}

                                                    IST

                                                </p>

                                                <p>
                                                    <strong>Examiner:</strong>
                                                    {{ selectedBooking.examiner_name }}
                                                </p>

                                                <p v-if="isReassigned(selectedBooking)"
                                                   class="text-primary">

                                                    Examiner has been reassigned.

                                                </p>

                                                <p class="mb-0">

                                                    <strong>Meeting:</strong>

                                                    <a
                                                        v-if="isSafeMeetingLink(
                                                            selectedBooking.meeting_link
                                                        )"
                                                        :href="selectedBooking.meeting_link"
                                                        target="_blank"
                                                        rel="noopener noreferrer"
                                                    >
                                                        Open Meeting
                                                    </a>

                                                    <span v-else>
                                                        Not available
                                                    </span>

                                                </p>

                                            </div>

                                        </div>


                                        <!-- Booking Information -->

                                        <div class="col-md-6">

                                            <div class="detail-panel">

                                                <h6>Booking Information</h6>

                                                <p>

                                                    <strong>Booked On:</strong>

                                                    {{ formatUtcDateTime(
                                                        selectedBooking.booking_date
                                                    ) }}

                                                </p>

                                                <p>

                                                    <strong>Status: </strong>

                                                    <span
                                                        class="badge"
                                                        :class="statusClass(
                                                            selectedBooking.booking_status
                                                        )"
                                                    >
                                                        {{ selectedBooking.booking_status }}
                                                    </span>

                                                </p>

                                                <p>
                                                    <strong>Schedule:</strong>
                                                    {{ selectedBooking.schedule_status }}
                                                </p>

                                                <p>
                                                    <strong>Slot Status:</strong>
                                                    {{ selectedBooking.slot_status }}
                                                </p>

                                                <p class="mb-0">
                                                    <strong>Slot Capacity:</strong>
                                                    {{ selectedBooking.slot_capacity }}
                                                </p>

                                            </div>

                                        </div>


                                        <!-- Evaluation Information -->

                                        <div class="col-12">

                                            <div class="detail-panel">

                                                <h6>Evaluation Information</h6>

                                                <p>

                                                    <strong>Status: </strong>

                                                    <span
                                                        class="badge"
                                                        :class="statusClass(
                                                            selectedBooking.evaluation_status
                                                        )"
                                                    >
                                                        {{ selectedBooking.evaluation_status }}
                                                    </span>

                                                </p>

                                                <p>

                                                    <strong>Results:</strong>

                                                    {{ selectedBooking.results_published
                                                        ? 'Published'
                                                        : 'Not Published'
                                                    }}

                                                </p>

                                                <template
                                                    v-if="
                                                        selectedBooking.total_marks
                                                        != null
                                                    "
                                                >

                                                    <p>

                                                        <strong>Total Marks:</strong>

                                                        {{ selectedBooking.total_marks }}
                                                        /
                                                        {{ selectedBooking.max_marks }}

                                                    </p>

                                                    <p class="mb-0">

                                                        <strong>Remarks:</strong>

                                                        {{ selectedBooking.remarks || '-' }}

                                                    </p>

                                                </template>

                                                <p v-else class="text-muted mb-0">

                                                    No submitted evaluation is available.

                                                </p>

                                            </div>

                                        </div>

                                    </div>

                                    <div class="alert alert-light border mt-3 mb-0">

                                        <strong>Modification Permission:</strong>

                                        {{ selectedBooking.modification_message }}

                                    </div>

                                </div>

                            </div>

                            <div class="modal-footer">

                                <button
                                    class="btn btn-secondary"
                                    @click="closeDetails"
                                >
                                    Close
                                </button>

                            </div>

                        </div>

                    </div>

                </div>


                <!-- Booking Action Modal -->

                <div
                    v-if="showActionModal"
                    class="modal d-block modal-backdrop-custom"
                    role="dialog"
                    aria-modal="true"
                    aria-labelledby="bookingActionTitle"
                    tabindex="-1"
                    @click.self="closeAction"
                    @keydown.esc="closeAction"
                >

                    <div class="modal-dialog modal-lg
                                modal-dialog-centered
                                modal-dialog-scrollable">

                        <div class="modal-content">

                            <div class="modal-header">

                                <h5
                                    id="bookingActionTitle"
                                    class="modal-title"
                                >
                                    {{ actionTitle }}
                                </h5>

                                <button
                                    class="btn-close"
                                    aria-label="Close"
                                    :disabled="processing"
                                    @click="closeAction"
                                ></button>

                            </div>

                            <form @submit.prevent="confirmAction">

                                <div class="modal-body">

                                    <div
                                        v-if="actionError"
                                        class="alert alert-danger"
                                    >
                                        {{ actionError }}
                                    </div>

                                    <!-- Current Booking -->

                                    <div
                                        v-if="actionBooking"
                                        class="detail-panel mb-3"
                                    >

                                        <h6>
                                            Current Booking
                                        </h6>

                                        <p>

                                            <strong>Student:</strong>

                                            {{ actionBooking.student_name }}

                                        </p>

                                        <p>

                                            <strong>Examination:</strong>

                                            {{ actionBooking.exam_name }}

                                        </p>

                                        <p>

                                            <strong>Examiner:</strong>

                                            {{ actionBooking.examiner_name }}

                                        </p>

                                        <p class="mb-0">

                                            <strong>Schedule:</strong>

                                            {{ formatDate(
                                                actionBooking.slot_date
                                            ) }}

                                            |

                                            {{ formatTime(
                                                actionBooking.slot_time
                                            ) }}

                                            -

                                            {{ formatTime(
                                                actionBooking.end_time
                                            ) }}

                                            IST

                                        </p>

                                    </div>


                                    <!-- Loading Available Options -->

                                    <div
                                        v-if="optionsLoading"
                                        class="alert alert-info"
                                    >
                                        Checking available options...
                                    </div>


                                    <!-- Reschedule Form -->

                                    <template
                                        v-else-if="pendingAction === 'reschedule'"
                                    >

                                        <div
                                            v-if="availableSlots.length === 0"
                                            class="alert alert-warning"
                                        >

                                            No eligible alternative slots
                                            are currently available.

                                        </div>

                                        <div v-else>

                                            <label
                                                class="form-label fw-semibold"
                                                for="targetSlot"
                                            >
                                                Select New Slot
                                            </label>

                                            <select
                                                id="targetSlot"
                                                class="form-select"
                                                v-model.number="actionForm.slot_id"
                                                :disabled="processing"
                                                required
                                            >

                                                <option value="">
                                                    Choose a slot
                                                </option>

                                                <option
                                                    v-for="slot in availableSlots"
                                                    :key="slot.id"
                                                    :value="slot.id"
                                                >

                                                    {{ formatDate(slot.slot_date) }}

                                                    |

                                                    {{ formatTime(slot.slot_time) }}

                                                    -

                                                    {{ formatTime(slot.end_time) }}

                                                    |

                                                    {{ slot.available_seats }}
                                                    seat(s) remaining

                                                </option>

                                            </select>

                                            <div
                                                v-if="selectedTargetSlot"
                                                class="detail-panel mt-3"
                                            >

                                                <h6>
                                                    New Schedule
                                                </h6>

                                                <p>

                                                    <strong>Examiner:</strong>

                                                    {{ selectedTargetSlot.examiner_name }}

                                                </p>

                                                <p>

                                                    <strong>Date:</strong>

                                                    {{ formatDate(
                                                        selectedTargetSlot.slot_date
                                                    ) }}

                                                </p>

                                                <p class="mb-0">

                                                    <strong>Time:</strong>

                                                    {{ formatTime(
                                                        selectedTargetSlot.slot_time
                                                    ) }}

                                                    -

                                                    {{ formatTime(
                                                        selectedTargetSlot.end_time
                                                    ) }}

                                                    IST

                                                </p>

                                            </div>

                                        </div>

                                        <div class="alert alert-info mt-3 mb-0">

                                            The original seat will be released,
                                            and the student will be moved to
                                            the selected slot. The examiner
                                            will change to the new slot's examiner.

                                        </div>

                                    </template>


                                    <!-- Reassign Examiner Form -->

                                    <template
                                        v-else-if="pendingAction === 'reassign'"
                                    >

                                        <div
                                            v-if="availableExaminers.length === 0"
                                            class="alert alert-warning"
                                        >

                                            No eligible replacement examiners
                                            are currently available.

                                        </div>

                                        <div v-else>

                                            <label
                                                class="form-label fw-semibold"
                                                for="targetExaminer"
                                            >
                                                Select Replacement Examiner
                                            </label>

                                            <select
                                                id="targetExaminer"
                                                class="form-select"
                                                v-model.number="actionForm.examiner_id"
                                                :disabled="processing"
                                                required
                                            >

                                                <option value="">
                                                    Choose an examiner
                                                </option>

                                                <option
                                                    v-for="examiner in availableExaminers"
                                                    :key="examiner.id"
                                                    :value="examiner.id"
                                                >

                                                    {{ examiner.name }}

                                                    -

                                                    {{ examiner.department || 'Department not specified' }}

                                                </option>

                                            </select>

                                            <div
                                                v-if="selectedTargetExaminer"
                                                class="detail-panel mt-3"
                                            >

                                                <h6>
                                                    Replacement Examiner
                                                </h6>

                                                <p>

                                                    <strong>Name:</strong>

                                                    {{ selectedTargetExaminer.name }}

                                                </p>

                                                <p>

                                                    <strong>Email:</strong>

                                                    {{ selectedTargetExaminer.email }}

                                                </p>

                                                <p class="mb-0">

                                                    <strong>Department:</strong>

                                                    {{ selectedTargetExaminer.department || '-' }}

                                                </p>

                                            </div>

                                        </div>

                                        <div class="alert alert-warning mt-3 mb-0">

                                            The examination date, time and
                                            meeting link will remain unchanged.
                                            Ensure that the replacement examiner
                                            is qualified and can access the meeting.

                                        </div>

                                    </template>


                                    <!-- Cancellation Form -->

                                    <template
                                        v-else-if="pendingAction === 'cancel'"
                                    >

                                        <label
                                            class="form-label fw-semibold"
                                            for="cancelReason"
                                        >
                                            Cancellation Reason
                                        </label>

                                        <textarea
                                            id="cancelReason"
                                            class="form-control"
                                            rows="4"
                                            maxlength="500"
                                            v-model="actionForm.reason"
                                            :disabled="processing"
                                            placeholder="Enter the reason for cancelling this booking..."
                                            required
                                        ></textarea>

                                        <small class="text-muted">

                                            {{ actionForm.reason.length }}/500 characters

                                        </small>

                                        <div class="alert alert-danger mt-3 mb-0">

                                            The booking will be cancelled,
                                            and its occupied seat will be released.
                                            The booking record will remain
                                            in the student's history.

                                        </div>

                                    </template>

                                    <p class="text-muted small mt-3 mb-0">

                                        The student will receive an automatic
                                        notification after a successful change.

                                    </p>

                                </div>

                                <div class="modal-footer">

                                    <button
                                        type="button"
                                        class="btn btn-secondary"
                                        :disabled="processing"
                                        @click="closeAction"
                                    >
                                        Close
                                    </button>

                                    <button
                                        type="submit"
                                        class="btn"
                                        :class="actionButtonClass"
                                        :disabled="!canSubmitAction"
                                    >

                                        {{ processing
                                            ? 'Processing...'
                                            : actionTitle
                                        }}

                                    </button>

                                </div>

                            </form>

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

    name: 'AdminBookings',

    components: {

        Navbar,

        Sidebar

    },

    data() {

        return {

            bookings: [],

            matchingBookings: 0,

            statistics: {

                total_bookings: 0,

                active_bookings: 0,

                upcoming_bookings: 0,

                ongoing_bookings: 0,

                awaiting_completion: 0,

                completed_bookings: 0,

                cancelled_bookings: 0,

                pending_evaluations: 0,

                evaluated_bookings: 0,

                published_results: 0

            },

            filterOptions: {

                examinations: [],

                examiners: [],

                booking_statuses: [],

                schedule_statuses: []

            },

            filters: {

                search: '',

                exam_id: '',

                examiner_id: '',

                booking_status: '',

                schedule_status: ''

            },

            loading: false,

            loadFailed: false,

            processing: false,

            successMessage: '',

            errorMessage: '',


            // Booking Details Modal

            showDetailsModal: false,

            selectedBooking: null,

            detailsLoading: false,

            detailsError: '',

            detailsRequestId: 0,


            // Booking Action Modal

            showActionModal: false,

            actionBooking: null,

            pendingAction: '',

            actionError: '',

            optionsLoading: false,

            actionRequestId: 0,

            availableSlots: [],

            availableExaminers: [],

            actionForm: {

                slot_id: '',

                examiner_id: '',

                reason: ''

            },

            componentActive: true

        }

    },

    computed: {

        statisticsCards() {

            return [

                {
                    title: 'Total Bookings',
                    value: this.statistics.total_bookings,
                    color: 'text-dark'
                },

                {
                    title: 'Active Bookings',
                    value: this.statistics.active_bookings,
                    color: 'text-primary'
                },

                {
                    title: 'Completed',
                    value: this.statistics.completed_bookings,
                    color: 'text-success'
                },

                {
                    title: 'Cancelled',
                    value: this.statistics.cancelled_bookings,
                    color: 'text-danger'
                },

                {
                    title: 'Pending Evaluations',
                    value: this.statistics.pending_evaluations,
                    color: 'text-warning'
                },

                {
                    title: 'Evaluated',
                    value: this.statistics.evaluated_bookings,
                    color: 'text-success'
                }

            ]

        },


        bookingOverview() {

            return [

                {
                    title: 'Upcoming',
                    value: this.statistics.upcoming_bookings,
                    color: 'text-primary'
                },

                {
                    title: 'Ongoing',
                    value: this.statistics.ongoing_bookings,
                    color: 'text-info'
                },

                {
                    title: 'Awaiting Completion',
                    value: this.statistics.awaiting_completion,
                    color: 'text-warning'
                },

                {
                    title: 'Completed',
                    value: this.statistics.completed_bookings,
                    color: 'text-success'
                },

                {
                    title: 'Cancelled',
                    value: this.statistics.cancelled_bookings,
                    color: 'text-danger'
                },

                {
                    title: 'Published Results',
                    value: this.statistics.published_results,
                    color: 'text-success'
                }

            ]

        },


        actionTitle() {

            const titles = {

                reschedule: 'Reschedule Booking',

                reassign: 'Reassign Examiner',

                cancel: 'Cancel Booking'

            }

            return titles[this.pendingAction] || 'Manage Booking'

        },


        actionButtonClass() {

            if (this.pendingAction === 'cancel') {

                return 'btn-danger'

            }

            if (this.pendingAction === 'reschedule') {

                return 'btn-warning'

            }

            return 'btn-gradex'

        },


        selectedTargetSlot() {

            return this.availableSlots.find(

                slot => slot.id === this.actionForm.slot_id

            ) || null

        },


        selectedTargetExaminer() {

            return this.availableExaminers.find(

                examiner => examiner.id === this.actionForm.examiner_id

            ) || null

        },


        canSubmitAction() {

            if (

                this.processing ||

                this.optionsLoading ||

                !this.actionBooking

            ) {

                return false

            }

            if (this.pendingAction === 'reschedule') {

                return this.actionBooking.can_reschedule &&
                       Boolean(this.selectedTargetSlot)

            }

            if (this.pendingAction === 'reassign') {

                return this.actionBooking.can_reassign &&
                       Boolean(this.selectedTargetExaminer)

            }

            if (this.pendingAction === 'cancel') {

                const reason = this.actionForm.reason.trim()

                return this.actionBooking.can_cancel &&
                       reason.length > 0 &&
                       reason.length <= 500

            }

            return false

        }

    },

    mounted() {

        this.loadPage()

    },

    beforeUnmount() {

        this.componentActive = false

        this.detailsRequestId++

        this.actionRequestId++

    },

    methods: {

        // ==================================================
        // Prepare Filter Parameters
        // ==================================================

        buildFilterParams() {

            const params = {}

            for (const [key, value] of Object.entries(this.filters)) {

                if (value !== '' && value !== null) {

                    params[key] = value

                }

            }

            return params

        },


        // ==================================================
        // Load Complete Booking Management Page
        // ==================================================

        async loadPage() {

            if (this.loading || !this.componentActive) {

                return

            }

            this.loading = true

            this.loadFailed = false

            this.errorMessage = ''

            try {

                const [

                    bookingResponse,

                    statisticsResponse,

                    filterResponse

                ] = await Promise.all([

                    api.get('/admin/bookings', {

                        params: this.buildFilterParams()

                    }),

                    api.get('/admin/bookings/statistics'),

                    api.get('/admin/bookings/filters')

                ])

                if (!this.componentActive) {

                    return

                }

                this.bookings = bookingResponse.data.bookings || []

                this.matchingBookings =

                    bookingResponse.data.matching_bookings ??

                    this.bookings.length

                this.statistics = statisticsResponse.data

                this.filterOptions = filterResponse.data

            }

            catch (error) {

                if (!this.componentActive) {

                    return

                }

                this.loadFailed = true

                this.bookings = []

                this.matchingBookings = 0

                if (!this.handleAuthError(error)) {

                    this.errorMessage =

                        error.response?.data?.message ||

                        'Unable to load booking management information.'

                }

            }

            finally {

                this.loading = false

            }

        },


        // ==================================================
        // Load Filtered Bookings
        // ==================================================

        async loadBookings() {

            if (this.loading || this.processing) {

                return

            }

            this.loading = true

            this.loadFailed = false

            this.errorMessage = ''

            try {

                const response = await api.get(

                    '/admin/bookings',

                    {

                        params: this.buildFilterParams()

                    }

                )

                if (!this.componentActive) {

                    return

                }

                this.bookings = response.data.bookings || []

                this.matchingBookings =

                    response.data.matching_bookings ??

                    this.bookings.length

            }

            catch (error) {

                if (!this.componentActive) {

                    return

                }

                this.loadFailed = true

                this.bookings = []

                this.matchingBookings = 0

                if (!this.handleAuthError(error)) {

                    this.errorMessage =

                        error.response?.data?.message ||

                        'Unable to retrieve student bookings.'

                }

            }

            finally {

                this.loading = false

            }

        },


        // ==================================================
        // Reset Search Filters
        // ==================================================

        async resetFilters() {

            if (this.loading || this.processing) {

                return

            }

            this.filters = {

                search: '',

                exam_id: '',

                examiner_id: '',

                booking_status: '',

                schedule_status: ''

            }

            await this.loadBookings()

        },


        // ==================================================
        // Retrieve Individual Booking Details
        // ==================================================

        async openDetails(bookingId) {

            if (this.processing) {

                return

            }

            const requestId = ++this.detailsRequestId

            this.selectedBooking = null

            this.detailsError = ''

            this.detailsLoading = true

            this.showDetailsModal = true

            this.$nextTick(() => {

                this.$el.querySelector(

                    '[aria-labelledby="bookingDetailsTitle"]'

                )?.focus()

            })

            try {

                const response = await api.get(

                    `/admin/bookings/${bookingId}`

                )

                if (

                    !this.componentActive ||

                    requestId !== this.detailsRequestId

                ) {

                    return

                }

                this.selectedBooking = response.data

            }

            catch (error) {

                if (

                    !this.componentActive ||

                    requestId !== this.detailsRequestId

                ) {

                    return

                }

                if (!this.handleAuthError(error)) {

                    this.detailsError =

                        error.response?.data?.message ||

                        'Unable to retrieve booking details.'

                }

            }

            finally {

                if (requestId === this.detailsRequestId) {

                    this.detailsLoading = false

                }

            }

        },


        closeDetails() {

            this.detailsRequestId++

            this.showDetailsModal = false

            this.selectedBooking = null

            this.detailsLoading = false

            this.detailsError = ''

        },


        // ==================================================
        // Open Booking Action Modal
        // ==================================================

        async openAction(booking, action) {

            if (this.processing || this.loading) {

                return

            }

            const permissions = {

                reschedule: booking.can_reschedule,

                reassign: booking.can_reassign,

                cancel: booking.can_cancel

            }

            if (!permissions[action]) {

                this.errorMessage =

                    booking.modification_message ||

                    'This booking cannot be modified.'

                return

            }

            const requestId = ++this.actionRequestId

            this.actionBooking = booking

            this.pendingAction = action

            this.actionError = ''

            this.availableSlots = []

            this.availableExaminers = []

            this.actionForm = {

                slot_id: '',

                examiner_id: '',

                reason: ''

            }

            this.optionsLoading = action !== 'cancel'

            this.showActionModal = true

            this.$nextTick(() => {

                this.$el.querySelector(

                    '[aria-labelledby="bookingActionTitle"]'

                )?.focus()

            })

            if (action === 'cancel') {

                return

            }

            try {

                const endpoint = action === 'reschedule'

                    ? `/admin/bookings/${booking.id}/available-slots`

                    : `/admin/bookings/${booking.id}/available-examiners`

                const response = await api.get(endpoint)

                if (

                    !this.componentActive ||

                    requestId !== this.actionRequestId

                ) {

                    return

                }

                if (action === 'reschedule') {

                    this.availableSlots = response.data.slots || []

                }

                else {

                    this.availableExaminers =

                        response.data.examiners || []

                }

            }

            catch (error) {

                if (

                    !this.componentActive ||

                    requestId !== this.actionRequestId

                ) {

                    return

                }

                if (!this.handleAuthError(error)) {

                    this.actionError =

                        error.response?.data?.message ||

                        'Unable to retrieve available options.'

                }

            }

            finally {

                if (requestId === this.actionRequestId) {

                    this.optionsLoading = false

                }

            }

        },


        // ==================================================
        // Close Booking Action Modal
        // ==================================================

        closeAction() {

            if (this.processing) {

                return

            }

            this.actionRequestId++

            this.showActionModal = false

            this.actionBooking = null

            this.pendingAction = ''

            this.actionError = ''

            this.optionsLoading = false

            this.availableSlots = []

            this.availableExaminers = []

            this.actionForm = {

                slot_id: '',

                examiner_id: '',

                reason: ''

            }

        },


        // ==================================================
        // Confirm Administrative Booking Action
        // ==================================================

        async confirmAction() {

            if (!this.canSubmitAction) {

                return

            }

            const bookingId = this.actionBooking.id

            const action = this.pendingAction

            let payload = {}

            if (action === 'reschedule') {

                payload = {

                    slot_id: this.actionForm.slot_id

                }

            }

            else if (action === 'reassign') {

                payload = {

                    examiner_id: this.actionForm.examiner_id

                }

            }

            else if (action === 'cancel') {

                payload = {

                    reason: this.actionForm.reason.trim()

                }

            }

            else {

                return

            }

            this.processing = true

            this.actionError = ''

            this.errorMessage = ''

            this.successMessage = ''

            try {

                const response = await api.patch(

                    `/admin/bookings/${bookingId}/${action}`,

                    payload

                )

                if (!this.componentActive) {

                    return

                }

                this.processing = false

                this.closeAction()

                this.successMessage =

                    response.data.message ||

                    'Booking updated successfully.'

                await this.loadPage()

            }

            catch (error) {

                if (!this.componentActive) {

                    return

                }

                if (!this.handleAuthError(error)) {

                    this.actionError =

                        error.response?.data?.message ||

                        'Unable to complete the requested action.'

                }

            }

            finally {

                this.processing = false

            }

        },


        // ==================================================
        // Check Examiner Reassignment
        // ==================================================

        isReassigned(booking) {

            return booking.assigned_examiner_id != null &&

                   booking.assigned_examiner_id !==

                   booking.slot_examiner_id

        },


        // ==================================================
        // Calculate Booking Progress Percentage
        // ==================================================

        bookingPercentage(count) {

            const total = this.statistics.total_bookings

            if (!total) {

                return '0%'

            }

            const percentage =

                (Number(count) || 0) / total * 100

            return `${Math.max(0, Math.min(percentage, 100))}%`

        },


        // ==================================================
        // Status Badge Styling
        // ==================================================

        statusClass(status) {

            const classes = {

                Booked: 'bg-primary',

                Completed: 'bg-success',

                Cancelled: 'bg-danger',

                Upcoming: 'bg-info text-dark',

                Ongoing: 'bg-primary',

                'Awaiting Completion': 'bg-warning text-dark',

                'Pending Evaluation': 'bg-warning text-dark',

                'Awaiting Publication': 'bg-info text-dark',

                Published: 'bg-success',

                Evaluated: 'bg-success',

                'Not Applicable': 'bg-secondary',

                Available: 'bg-success',

                Full: 'bg-warning text-dark',

                Closed: 'bg-danger',

                Unavailable: 'bg-secondary'

            }

            return classes[status] || 'bg-secondary'

        },


        // ==================================================
        // Format Examination Date
        // ==================================================

        formatDate(value) {

            if (!value) {

                return '-'

            }

            const date = new Date(`${value}T00:00:00Z`)

            if (Number.isNaN(date.getTime())) {

                return '-'

            }

            return new Intl.DateTimeFormat(

                'en-IN',

                {

                    timeZone: 'UTC',

                    day: '2-digit',

                    month: 'short',

                    year: 'numeric'

                }

            ).format(date)

        },


        // ==================================================
        // Format Examination Time
        // ==================================================

        formatTime(value) {

            if (!value) {

                return '-'

            }

            const [hours, minutes] = value.split(':')

            const hour = Number(hours)

            const period = hour >= 12 ? 'PM' : 'AM'

            return `${hour % 12 || 12}:${minutes} ${period}`

        },


        // ==================================================
        // Convert UTC Booking Timestamp to IST
        // ==================================================

        formatUtcDateTime(value) {

            if (!value) {

                return '-'

            }

            const timestamp = String(value)

            const hasTimezone =

                /(?:Z|[+-]\d{2}:\d{2})$/i.test(timestamp)

            const date = new Date(

                hasTimezone ? timestamp : timestamp + 'Z'

            )

            if (Number.isNaN(date.getTime())) {

                return '-'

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

            ).format(date)

        },


        // ==================================================
        // Validate Meeting Link
        // ==================================================

        isSafeMeetingLink(value) {

            if (!value) {

                return false

            }

            try {

                const url = new URL(value)

                return ['http:', 'https:'].includes(url.protocol)

            }

            catch {

                return false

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

                this.$router.replace('/')

                return true

            }

            return false

        }

    }

}

</script>


<style scoped>

.schedule-cell {

    min-width: 150px;

}

.action-buttons {

    min-width: 180px;

}

.detail-panel {

    background-color: #f3f5f9;

    border: 1px solid #e5e7eb;

    border-radius: 8px;

    padding: 16px;

    height: 100%;

    overflow-wrap: anywhere;

}

.detail-panel p {

    font-size: 14px;

    margin-bottom: 10px;

}

.modal-backdrop-custom {

    background-color: rgba(0, 0, 0, 0.5);

}

</style>
