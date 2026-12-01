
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
                            Slot Management
                        </h2>

                        <p class="text-muted mb-0">
                            Monitor examination schedules,
                            capacity and slot availability.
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
                    role="status"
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
                    role="alert"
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

                <!-- Overall Occupancy -->

                <div class="card gradex-card p-4 mb-4">

                    <h5 class="mb-3">
                        Overall Slot Occupancy
                    </h5>

                    <div class="row g-3 mb-3">

                        <div class="col-6 col-md-3">

                            <small class="text-muted">
                                Total Capacity
                            </small>

                            <h4>
                                {{ statistics.total_capacity }}
                            </h4>

                        </div>

                        <div class="col-6 col-md-3">

                            <small class="text-muted">
                                Occupied Seats
                            </small>

                            <h4 class="text-primary">
                                {{ statistics.total_booked_seats }}
                            </h4>

                        </div>

                        <div class="col-6 col-md-3">

                            <small class="text-muted">
                                Remaining Open-slot Seats
                            </small>

                            <h4 class="text-success">
                                {{ statistics.total_available_seats }}
                            </h4>

                        </div>

                        <div class="col-6 col-md-3">

                            <small class="text-muted">
                                Occupancy
                            </small>

                            <h4>
                                {{ statistics.occupancy_percentage }}%
                            </h4>

                        </div>

                    </div>

                    <div class="progress occupancy-progress">

                        <div
                            class="progress-bar"
                            :class="occupancyColor(
                                statistics.occupancy_percentage
                            )"
                            role="progressbar"
                            :style="{
                                width: progressWidth(
                                    statistics.occupancy_percentage
                                )
                            }"
                            :aria-valuenow="
                                Math.min(
                                    statistics.occupancy_percentage,
                                    100
                                )
                            "
                            aria-valuemin="0"
                            aria-valuemax="100"
                            aria-label="Overall slot occupancy"
                        ></div>

                    </div>

                    <div class="d-flex flex-wrap gap-4 mt-3">

                        <small class="text-success">

                            Completed Bookings:
                            {{ statistics.total_completed_bookings }}

                        </small>

                        <small class="text-danger">

                            Cancelled Bookings:
                            {{ statistics.total_cancelled_bookings }}

                        </small>

                    </div>

                    <small class="text-muted d-block mt-2">

                        Occupancy includes historical slots.
                        Remaining seats do not guarantee that
                        examination booking is currently open.

                    </small>

                </div>

                <!-- Search and Filters -->

                <div class="card gradex-card p-4 mb-4">

                    <h5 class="mb-3">
                        Search and Filter Slots
                    </h5>

                    <form @submit.prevent="loadSlots">

                        <fieldset :disabled="loading || processing">

                            <div class="row g-3">

                                <div class="col-12">

                                    <label
                                        for="slotSearch"
                                        class="form-label"
                                    >
                                        Search
                                    </label>

                                    <input
                                        id="slotSearch"
                                        type="text"
                                        class="form-control"
                                        v-model.trim="filters.search"
                                        placeholder="Search examination, course or examiner..."
                                    />

                                </div>

                                <!-- Examination Filter -->

                                <div class="col-md-6 col-xl-3">

                                    <label
                                        for="examFilter"
                                        class="form-label"
                                    >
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

                                    <label
                                        for="examinerFilter"
                                        class="form-label"
                                    >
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

                                <!-- Status Filter -->

                                <div class="col-md-6 col-xl-3">

                                    <label
                                        for="statusFilter"
                                        class="form-label"
                                    >
                                        Slot Status
                                    </label>

                                    <select
                                        id="statusFilter"
                                        class="form-select"
                                        v-model="filters.status"
                                    >

                                        <option value="">
                                            All Statuses
                                        </option>

                                        <option
                                            v-for="status in filterOptions.statuses"
                                            :key="status"
                                            :value="status"
                                        >
                                            {{ status }}
                                        </option>

                                    </select>

                                </div>

                                <!-- Date Filter -->

                                <div class="col-md-6 col-xl-3">

                                    <label
                                        for="slotDateFilter"
                                        class="form-label"
                                    >
                                        Slot Date
                                    </label>

                                    <input
                                        id="slotDateFilter"
                                        type="date"
                                        class="form-control"
                                        v-model="filters.slot_date"
                                    />

                                </div>

                                <div class="col-12">

                                    <div class="d-flex flex-wrap gap-2">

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

                            </div>

                        </fieldset>

                    </form>

                </div>

                <!-- Slot List Heading -->

                <div class="d-flex flex-wrap justify-content-between
                            align-items-center gap-2 mb-3">

                    <h5 class="mb-0">
                        Examination Slots
                    </h5>

                    <small class="text-muted">

                        Showing {{ matchingSlots }} slot(s)

                    </small>

                </div>

                <!-- Loading State -->

                <div
                    v-if="loading"
                    class="alert alert-info"
                >
                    Loading examination slots...
                </div>

                <!-- Failed Request -->

                <div
                    v-else-if="loadFailed"
                    class="card gradex-card p-5 text-center"
                >

                    <h5>Unable to Load Slots</h5>

                    <button
                        class="btn btn-gradex align-self-center mt-3"
                        @click="loadPage"
                    >
                        Retry
                    </button>

                </div>

                <!-- Empty State -->

                <div
                    v-else-if="slots.length === 0"
                    class="card gradex-card p-5 text-center"
                >

                    <h5>No Examination Slots Found</h5>

                    <p class="text-muted">

                        No slots match the selected filters,
                        or examiners have not created slots yet.

                    </p>

                    <button
                        class="btn btn-outline-secondary align-self-center"
                        @click="resetFilters"
                    >
                        Clear Filters
                    </button>

                </div>

                <!-- Slot Table -->

                <div v-else class="card gradex-card p-3">

                    <div class="table-responsive">

                        <table class="table table-hover
                                      gradex-table align-middle mb-0">

                            <thead>

                                <tr>

                                    <th>ID</th>

                                    <th>Examination</th>

                                    <th>Examiner</th>

                                    <th>Schedule (IST)</th>

                                    <th>Capacity</th>

                                    <th>Status</th>

                                    <th>Actions</th>

                                </tr>

                            </thead>

                            <tbody>

                                <tr
                                    v-for="slot in slots"
                                    :key="slot.id"
                                >

                                    <td>
                                        #{{ slot.id }}
                                    </td>

                                    <td>

                                        <div class="fw-semibold">

                                            {{ slot.exam_name }}

                                        </div>

                                        <small class="text-muted">

                                            {{ slot.course_code }} -
                                            {{ slot.course_name }}

                                        </small>

                                    </td>

                                    <td>
                                        {{ slot.examiner_name }}
                                    </td>

                                    <td class="schedule-cell">

                                        <div>

                                            {{ formatDate(slot.slot_date) }}

                                        </div>

                                        <small class="text-muted">

                                            {{ formatTime(slot.slot_time) }}
                                            -
                                            {{ formatTime(slot.end_time) }}

                                        </small>

                                    </td>

                                    <td class="capacity-cell">

                                        <div class="small mb-1">

                                            {{ slot.booked_count }}
                                            /
                                            {{ slot.capacity }} booked

                                        </div>

                                        <div class="progress slot-progress">

                                            <div
                                                class="progress-bar"
                                                :class="occupancyColor(
                                                    slot.occupancy_percentage
                                                )"
                                                :style="{
                                                    width: progressWidth(
                                                        slot.occupancy_percentage
                                                    )
                                                }"
                                            ></div>

                                        </div>

                                        <small class="text-muted">

                                            {{ slot.available_seats }}
                                            remaining

                                        </small>

                                    </td>

                                    <td>

                                        <span
                                            class="badge"
                                            :class="statusClass(slot.status)"
                                        >

                                            {{ slot.status }}

                                        </span>

                                    </td>

                                    <td>

                                        <div class="d-flex flex-wrap gap-1
                                                    action-buttons">

                                            <button
                                                class="btn btn-outline-primary btn-sm"
                                                :disabled="processing"
                                                @click="openDetails(slot.id)"
                                            >
                                                Details
                                            </button>

                                            <button
                                                class="btn btn-outline-secondary btn-sm"
                                                :disabled="processing"
                                                @click="openBookings(slot.id)"
                                            >
                                                Students
                                            </button>

                                            <button
                                                v-if="slot.stored_status === 'Closed'"
                                                class="btn btn-outline-success btn-sm"
                                                :disabled="
                                                    processing ||
                                                    !slot.can_change_status
                                                "
                                                :title="slot.status_message"
                                                @click="openAction(slot, 'reopen')"
                                            >
                                                Reopen
                                            </button>

                                            <button
                                                v-else
                                                class="btn btn-outline-warning btn-sm"
                                                :disabled="
                                                    processing ||
                                                    !slot.can_change_status
                                                "
                                                :title="slot.status_message"
                                                @click="openAction(slot, 'close')"
                                            >
                                                Close
                                            </button>

                                            <button
                                                class="btn btn-outline-danger btn-sm"
                                                :disabled="
                                                    processing ||
                                                    !slot.can_delete
                                                "
                                                :title="slot.deletion_message"
                                                @click="openAction(slot, 'delete')"
                                            >
                                                Delete
                                            </button>

                                        </div>

                                    </td>

                                </tr>

                            </tbody>

                        </table>

                    </div>

                </div>

                <!-- Slot Details / Booked Students Modal -->

                <div
                    v-if="showDetailsModal"
                    class="modal d-block modal-backdrop-custom"
                    role="dialog"
                    aria-modal="true"
                    aria-labelledby="slotDetailsTitle"
                    tabindex="-1"
                    @click.self="closeDetailsModal"
                    @keydown.esc="closeDetailsModal"
                >

                    <div class="modal-dialog modal-xl
                                modal-dialog-centered
                                modal-dialog-scrollable">

                        <div class="modal-content">

                            <div class="modal-header">

                                <h5
                                    id="slotDetailsTitle"
                                    class="modal-title"
                                >

                                    {{ detailsMode === 'bookings'
                                        ? 'Booked Students'
                                        : 'Slot Details'
                                    }}

                                </h5>

                                <button
                                    class="btn-close"
                                    aria-label="Close"
                                    @click="closeDetailsModal"
                                ></button>

                            </div>

                            <div class="modal-body">

                                <div
                                    v-if="detailsLoading"
                                    class="alert alert-info"
                                >
                                    Loading slot information...
                                </div>

                                <div
                                    v-else-if="detailsError"
                                    class="alert alert-danger"
                                >
                                    {{ detailsError }}
                                </div>

                                <div v-else-if="selectedSlot">

                                    <h4>
                                        {{ selectedSlot.exam_name }}
                                    </h4>

                                    <p class="text-muted">

                                        {{ selectedSlot.course_code }}
                                        -
                                        {{ selectedSlot.course_name }}

                                    </p>

                                    <div class="row g-3 mb-4">

                                        <div class="col-md-6">

                                            <div class="detail-panel">

                                                <h6>Examination Information</h6>

                                                <p>
                                                    <strong>Slot ID:</strong>
                                                    #{{ selectedSlot.id }}
                                                </p>

                                                <p>
                                                    <strong>Exam Type:</strong>
                                                    {{ selectedSlot.exam_type }}
                                                </p>

                                                <p>
                                                    <strong>Exam Status:</strong>
                                                    {{ selectedSlot.exam_status }}
                                                </p>

                                                <p>
                                                    <strong>Duration:</strong>
                                                    {{ selectedSlot.duration }}
                                                    minutes
                                                </p>

                                                <p class="mb-0">
                                                    <strong>Booking:</strong>

                                                    {{ selectedSlot.booking_open
                                                        ? 'Open'
                                                        : 'Closed'
                                                    }}
                                                </p>

                                            </div>

                                        </div>

                                        <div class="col-md-6">

                                            <div class="detail-panel">

                                                <h6>Examiner and Schedule</h6>

                                                <p>
                                                    <strong>Examiner:</strong>
                                                    {{ selectedSlot.examiner_name }}
                                                </p>

                                                <p>
                                                    <strong>Email:</strong>
                                                    {{ selectedSlot.examiner_email }}
                                                </p>

                                                <p>
                                                    <strong>Date:</strong>
                                                    {{ formatDate(
                                                        selectedSlot.slot_date
                                                    ) }}
                                                </p>

                                                <p>
                                                    <strong>Time:</strong>

                                                    {{ formatTime(
                                                        selectedSlot.slot_time
                                                    ) }}

                                                    -

                                                    {{ formatTime(
                                                        selectedSlot.end_time
                                                    ) }}

                                                    IST
                                                </p>

                                                <p class="mb-0">

                                                    <strong>Meeting Link:</strong>

                                                    <a
                                                        v-if="isSafeMeetingLink(
                                                            selectedSlot.meeting_link
                                                        )"
                                                        :href="selectedSlot.meeting_link"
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

                                    </div>

                                    <!-- Capacity Summary -->

                                    <h6 class="mb-3">
                                        Capacity and Booking Summary
                                    </h6>

                                    <div class="row g-3 mb-3">

                                        <div
                                            v-for="stat in selectedSlotStatistics"
                                            :key="stat.title"
                                            class="col-6 col-md-4"
                                        >

                                            <div class="detail-panel">

                                                <small class="text-muted">
                                                    {{ stat.title }}
                                                </small>

                                                <h4
                                                    class="mb-0"
                                                    :class="stat.color"
                                                >
                                                    {{ stat.value }}
                                                </h4>

                                            </div>

                                        </div>

                                    </div>

                                    <div class="progress occupancy-progress mb-2">

                                        <div
                                            class="progress-bar"
                                            :class="occupancyColor(
                                                selectedSlot.occupancy_percentage
                                            )"
                                            :style="{
                                                width: progressWidth(
                                                    selectedSlot.occupancy_percentage
                                                )
                                            }"
                                        ></div>

                                    </div>

                                    <p class="text-muted small">

                                        Occupancy:
                                        {{ selectedSlot.occupancy_percentage }}%

                                    </p>

                                    <p>

                                        <strong>Slot Status: </strong>

                                        <span
                                            class="badge"
                                            :class="statusClass(selectedSlot.status)"
                                        >
                                            {{ selectedSlot.status }}
                                        </span>

                                    </p>

                                    <!-- Permission Messages -->

                                    <div class="alert alert-light border">

                                        <p class="small mb-2">

                                            <strong>Availability Control:</strong>

                                            {{ selectedSlot.status_message }}

                                        </p>

                                        <p class="small mb-0">

                                            <strong>Deletion Permission:</strong>

                                            {{ selectedSlot.deletion_message }}

                                        </p>

                                    </div>

                                    <!-- Booked Students Table -->

                                    <div v-if="detailsMode === 'bookings'">

                                        <hr />

                                        <div class="d-flex flex-wrap
                                                    justify-content-between
                                                    align-items-center gap-2 mb-3">

                                            <h5 class="mb-0">
                                                Student Booking Records
                                            </h5>

                                            <small class="text-muted">

                                                {{ slotBookings.length }}
                                                record(s)

                                            </small>

                                        </div>

                                        <div
                                            v-if="slotBookings.length === 0"
                                            class="alert alert-info"
                                        >
                                            No students have booked this slot.
                                        </div>

                                        <div v-else class="table-responsive">

                                            <table class="table table-bordered
                                                          gradex-table align-middle">

                                                <thead>

                                                    <tr>

                                                        <th>Booking ID</th>

                                                        <th>Student</th>

                                                        <th>Contact</th>

                                                        <th>Assigned Examiner</th>

                                                        <th>Booked On (IST)</th>

                                                        <th>Booking Status</th>

                                                        <th>Evaluation</th>

                                                    </tr>

                                                </thead>

                                                <tbody>

                                                    <tr
                                                        v-for="booking in slotBookings"
                                                        :key="booking.booking_id"
                                                    >

                                                        <td>
                                                            #{{ booking.booking_id }}
                                                        </td>

                                                        <td>

                                                            <strong>
                                                                {{ booking.student_name }}
                                                            </strong>

                                                            <div class="small text-muted">

                                                                Student #{{ booking.student_id }}

                                                            </div>

                                                            <small
                                                                v-if="booking.student_is_blocked"
                                                                class="text-danger"
                                                            >
                                                                Blocked Account
                                                            </small>

                                                        </td>

                                                        <td>

                                                            <div>
                                                                {{ booking.student_email }}
                                                            </div>

                                                            <small class="text-muted">

                                                                {{ booking.student_phone || '-' }}

                                                            </small>

                                                        </td>

                                                        <td>
                                                            {{ booking.examiner_name }}
                                                        </td>

                                                        <td>

                                                            {{ formatUtcDateTime(
                                                                booking.booking_date
                                                            ) }}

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

                                                    </tr>

                                                </tbody>

                                            </table>

                                        </div>

                                    </div>

                                </div>

                            </div>

                            <div class="modal-footer">

                                <button
                                    v-if="
                                        selectedSlot &&
                                        detailsMode === 'details' &&
                                        !detailsLoading
                                    "
                                    class="btn btn-gradex"
                                    @click="openBookings(selectedSlot.id)"
                                >
                                    View Booked Students
                                </button>

                                <button
                                    class="btn btn-secondary"
                                    @click="closeDetailsModal"
                                >
                                    Close
                                </button>

                            </div>

                        </div>

                    </div>

                </div>

                <!-- Action Confirmation Modal -->

                <div
                    v-if="showActionModal"
                    class="modal d-block modal-backdrop-custom"
                    role="dialog"
                    aria-modal="true"
                    aria-labelledby="slotActionTitle"
                    tabindex="-1"
                    @click.self="closeActionModal"
                    @keydown.esc="closeActionModal"
                >

                    <div class="modal-dialog modal-dialog-centered">

                        <div class="modal-content">

                            <div class="modal-header">

                                <h5
                                    id="slotActionTitle"
                                    class="modal-title"
                                >
                                    {{ actionTitle }}
                                </h5>

                                <button
                                    class="btn-close"
                                    aria-label="Close"
                                    :disabled="processing"
                                    @click="closeActionModal"
                                ></button>

                            </div>

                            <div class="modal-body">

                                <div
                                    v-if="actionError"
                                    class="alert alert-danger"
                                >
                                    {{ actionError }}
                                </div>

                                <p>
                                    {{ actionDescription }}
                                </p>

                                <div
                                    v-if="actionSlot"
                                    class="detail-panel mb-3"
                                >

                                    <h6>
                                        {{ actionSlot.exam_name }}
                                    </h6>

                                    <p class="mb-1">

                                        Examiner:
                                        {{ actionSlot.examiner_name }}

                                    </p>

                                    <p class="mb-1">

                                        Date:
                                        {{ formatDate(actionSlot.slot_date) }}

                                    </p>

                                    <p class="mb-1">

                                        Time:
                                        {{ formatTime(actionSlot.slot_time) }}
                                        -
                                        {{ formatTime(actionSlot.end_time) }}

                                    </p>

                                    <p class="mb-0">

                                        Booked:
                                        {{ actionSlot.booked_count }}
                                        /
                                        {{ actionSlot.capacity }}

                                    </p>

                                </div>

                                <div
                                    v-if="pendingAction === 'close'"
                                    class="alert alert-warning mb-0"
                                >

                                    Existing student bookings will
                                    remain unchanged. New bookings
                                    for this slot will be prevented.

                                </div>

                                <div
                                    v-else-if="pendingAction === 'reopen'"
                                    class="alert alert-info mb-0"
                                >

                                    The slot will become Available
                                    or Full depending on its remaining
                                    capacity. Examination booking rules
                                    will still apply.

                                </div>

                                <div
                                    v-else
                                    class="alert alert-danger mb-0"
                                >

                                    This action permanently deletes
                                    the slot and cannot be undone.

                                </div>

                            </div>

                            <div class="modal-footer">

                                <button
                                    class="btn btn-secondary"
                                    :disabled="processing"
                                    @click="closeActionModal"
                                >
                                    Cancel
                                </button>

                                <button
                                    class="btn"
                                    :class="actionButtonClass"
                                    :disabled="processing"
                                    @click="confirmAction"
                                >

                                    {{ processing
                                        ? 'Processing...'
                                        : actionTitle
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

    name: 'AdminSlots',

    components: {

        Navbar,

        Sidebar

    },

    data() {

        return {

            // Slot Records

            slots: [],

            matchingSlots: 0,


            // Statistics

            statistics: {

                total_slots: 0,

                available_slots: 0,

                full_slots: 0,

                closed_slots: 0,

                expired_slots: 0,

                total_capacity: 0,

                total_booked_seats: 0,

                total_available_seats: 0,

                total_completed_bookings: 0,

                total_cancelled_bookings: 0,

                occupancy_percentage: 0

            },


            // Filter Options

            filterOptions: {

                examinations: [],

                examiners: [],

                statuses: [
                    'Available',
                    'Full',
                    'Closed',
                    'Expired'
                ]

            },


            // Selected Filters

            filters: {

                search: '',

                exam_id: '',

                examiner_id: '',

                status: '',

                slot_date: ''

            },


            // Loading and Processing

            loading: false,

            loadFailed: false,

            processing: false,


            // Messages

            successMessage: '',

            errorMessage: '',


            // Details Modal

            showDetailsModal: false,

            detailsMode: 'details',

            selectedSlot: null,

            slotBookings: [],

            detailsLoading: false,

            detailsError: '',

            detailsRequestId: 0,


            // Confirmation Modal

            showActionModal: false,

            actionSlot: null,

            pendingAction: '',

            actionError: '',


            // Component State

            componentActive: true

        }

    },

    computed: {

        // ==================================================
        // Statistics Cards
        // ==================================================

        statisticsCards() {

            return [

                {
                    title: 'Total Slots',
                    value: this.statistics.total_slots,
                    color: 'text-dark'
                },

                {
                    title: 'Available Slots',
                    value: this.statistics.available_slots,
                    color: 'text-success'
                },

                {
                    title: 'Full Slots',
                    value: this.statistics.full_slots,
                    color: 'text-warning'
                },

                {
                    title: 'Closed Slots',
                    value: this.statistics.closed_slots,
                    color: 'text-danger'
                },

                {
                    title: 'Expired Slots',
                    value: this.statistics.expired_slots,
                    color: 'text-secondary'
                },

                {
                    title: 'Remaining Open-slot Seats',
                    value: this.statistics.total_available_seats,
                    color: 'text-primary'
                }

            ]

        },


        // ==================================================
        // Selected Slot Statistics
        // ==================================================

        selectedSlotStatistics() {

            if (!this.selectedSlot) {

                return []

            }

            const slot = this.selectedSlot

            return [

                {
                    title: 'Total Capacity',
                    value: slot.capacity,
                    color: 'text-dark'
                },

                {
                    title: 'Booked Seats',
                    value: slot.booked_count,
                    color: 'text-primary'
                },

                {
                    title: 'Remaining Seats',
                    value: slot.available_seats,
                    color: 'text-success'
                },

                {
                    title: 'Completed Bookings',
                    value: slot.completed_bookings,
                    color: 'text-success'
                },

                {
                    title: 'Cancelled Bookings',
                    value: slot.cancelled_bookings,
                    color: 'text-danger'
                },

                {
                    title: 'Occupancy',
                    value: `${slot.occupancy_percentage}%`,
                    color: 'text-primary'
                }

            ]

        },


        // ==================================================
        // Action Confirmation Title
        // ==================================================

        actionTitle() {

            const titles = {

                close: 'Close Slot',

                reopen: 'Reopen Slot',

                delete: 'Delete Slot'

            }

            return titles[this.pendingAction] || 'Confirm Action'

        },


        // ==================================================
        // Action Confirmation Description
        // ==================================================

        actionDescription() {

            const descriptions = {

                close: 'Are you sure you want to close this slot?',

                reopen: 'Are you sure you want to reopen this slot?',

                delete: 'Are you sure you want to permanently delete this slot?'

            }

            return descriptions[this.pendingAction] || ''

        },


        // ==================================================
        // Action Button Styling
        // ==================================================

        actionButtonClass() {

            if (this.pendingAction === 'reopen') {

                return 'btn-success'

            }

            if (this.pendingAction === 'close') {

                return 'btn-warning'

            }

            return 'btn-danger'

        }

    },

    mounted() {

        this.loadPage()

    },

    beforeUnmount() {

        this.componentActive = false

        this.detailsRequestId++

    },

    methods: {

        // ==================================================
        // Prepare API Filter Parameters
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
        // Load Complete Admin Slot Page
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
                    slotsResponse,
                    statisticsResponse,
                    filtersResponse
                ] = await Promise.all([

                    api.get('/admin/slots', {

                        params: this.buildFilterParams()

                    }),

                    api.get('/admin/slots/statistics'),

                    api.get('/admin/slots/filters')

                ])

                if (!this.componentActive) {

                    return

                }

                this.slots = slotsResponse.data.slots || []

                this.matchingSlots =

                    slotsResponse.data.matching_slots ??

                    this.slots.length

                this.statistics = statisticsResponse.data

                this.filterOptions = filtersResponse.data

            }

            catch (error) {

                if (!this.componentActive) {

                    return

                }

                this.loadFailed = true

                this.slots = []

                this.matchingSlots = 0

                if (!this.handleAuthError(error)) {

                    this.errorMessage =

                        error.response?.data?.message ||

                        'Unable to load slot management information.'

                }

            }

            finally {

                this.loading = false

            }

        },


        // ==================================================
        // Retrieve Filtered Slots
        // ==================================================

        async loadSlots() {

            if (this.loading || this.processing) {

                return

            }

            this.loading = true

            this.loadFailed = false

            this.errorMessage = ''

            try {

                const response = await api.get(

                    '/admin/slots',

                    {

                        params: this.buildFilterParams()

                    }

                )

                if (!this.componentActive) {

                    return

                }

                this.slots = response.data.slots || []

                this.matchingSlots =

                    response.data.matching_slots ??

                    this.slots.length

            }

            catch (error) {

                if (!this.componentActive) {

                    return

                }

                this.loadFailed = true

                this.slots = []

                this.matchingSlots = 0

                if (!this.handleAuthError(error)) {

                    this.errorMessage =

                        error.response?.data?.message ||

                        'Unable to retrieve examination slots.'

                }

            }

            finally {

                this.loading = false

            }

        },


        // ==================================================
        // Reset Filters
        // ==================================================

        async resetFilters() {

            if (this.loading || this.processing) {

                return

            }

            this.filters = {

                search: '',

                exam_id: '',

                examiner_id: '',

                status: '',

                slot_date: ''

            }

            this.successMessage = ''

            await this.loadSlots()

        },


        // ==================================================
        // Open Slot Details
        // ==================================================

        async openDetails(slotId) {

            await this.loadSlotDetails(slotId, 'details')

        },


        // ==================================================
        // Open Booked Students
        // ==================================================

        async openBookings(slotId) {

            await this.loadSlotDetails(slotId, 'bookings')

        },


        // ==================================================
        // Retrieve Individual Slot Information
        // ==================================================

        async loadSlotDetails(slotId, mode) {

            if (this.processing) {

                return

            }

            const requestId = ++this.detailsRequestId

            this.detailsMode = mode

            this.selectedSlot = null

            this.slotBookings = []

            this.detailsError = ''

            this.detailsLoading = true

            this.showDetailsModal = true

            this.$nextTick(() => {

                this.$el.querySelector(

                    '[aria-labelledby="slotDetailsTitle"]'

                )?.focus()

            })

            try {

                const endpoint = mode === 'bookings'

                    ? `/admin/slots/${slotId}/bookings`

                    : `/admin/slots/${slotId}`

                const response = await api.get(endpoint)

                if (

                    !this.componentActive ||

                    requestId !== this.detailsRequestId

                ) {

                    return

                }

                if (mode === 'bookings') {

                    this.selectedSlot = response.data.slot

                    this.slotBookings = response.data.bookings || []

                }

                else {

                    this.selectedSlot = response.data

                }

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

                        'Unable to retrieve slot details.'

                }

            }

            finally {

                if (requestId === this.detailsRequestId) {

                    this.detailsLoading = false

                }

            }

        },


        // ==================================================
        // Close Details Modal
        // ==================================================

        closeDetailsModal() {

            this.detailsRequestId++

            this.showDetailsModal = false

            this.selectedSlot = null

            this.slotBookings = []

            this.detailsError = ''

            this.detailsLoading = false

        },


        // ==================================================
        // Open Action Confirmation
        // ==================================================

        openAction(slot, action) {

            if (this.processing || this.loading) {

                return

            }

            if (action === 'delete' && !slot.can_delete) {

                this.errorMessage = slot.deletion_message

                return

            }

            if (

                ['close', 'reopen'].includes(action) &&

                !slot.can_change_status

            ) {

                this.errorMessage = slot.status_message

                return

            }

            this.actionSlot = slot

            this.pendingAction = action

            this.actionError = ''

            this.showActionModal = true

            this.$nextTick(() => {

                this.$el.querySelector(

                    '[aria-labelledby="slotActionTitle"]'

                )?.focus()

            })

        },


        // ==================================================
        // Close Action Modal
        // ==================================================

        closeActionModal() {

            if (this.processing) {

                return

            }

            this.showActionModal = false

            this.actionSlot = null

            this.pendingAction = ''

            this.actionError = ''

        },


        // ==================================================
        // Confirm Slot Action
        // ==================================================

        async confirmAction() {

            if (

                this.processing ||

                !this.actionSlot ||

                !['close', 'reopen', 'delete'].includes(
                    this.pendingAction
                )

            ) {

                return

            }

            const slotId = this.actionSlot.id

            const action = this.pendingAction

            this.processing = true

            this.actionError = ''

            this.successMessage = ''

            this.errorMessage = ''

            try {

                let response

                if (action === 'delete') {

                    response = await api.delete(

                        `/admin/slots/${slotId}`

                    )

                }

                else {

                    response = await api.patch(

                        `/admin/slots/${slotId}/status`,

                        {

                            action: action

                        }

                    )

                }

                if (!this.componentActive) {

                    return

                }

                this.showActionModal = false

                this.actionSlot = null

                this.pendingAction = ''

                this.successMessage =

                    response.data.message ||

                    'Slot updated successfully.'

                await this.loadPage()

            }

            catch (error) {

                if (!this.componentActive) {

                    return

                }

                if (!this.handleAuthError(error)) {

                    this.actionError =

                        error.response?.data?.message ||

                        'Unable to perform the requested slot action.'

                }

            }

            finally {

                this.processing = false

            }

        },


        // ==================================================
        // Status Badge Styling
        // ==================================================

        statusClass(status) {

            const classes = {

                Available: 'bg-success',

                Full: 'bg-warning text-dark',

                Closed: 'bg-danger',

                Expired: 'bg-secondary',

                Booked: 'bg-primary',

                Completed: 'bg-success',

                Cancelled: 'bg-danger',

                Evaluated: 'bg-success',

                'Pending Evaluation': 'bg-warning text-dark',

                'Not Applicable': 'bg-secondary'

            }

            return classes[status] || 'bg-secondary'

        },


        // ==================================================
        // Occupancy Progress Bar Styling
        // ==================================================

        occupancyColor(percentage) {

            if (percentage >= 100) {

                return 'bg-danger'

            }

            if (percentage >= 75) {

                return 'bg-warning'

            }

            return 'bg-success'

        },


        // ==================================================
        // Safe Progress Bar Width
        // ==================================================

        progressWidth(percentage) {

            const value = Number(percentage) || 0

            return `${Math.max(0, Math.min(value, 100))}%`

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
        // Format Slot Time
        // ==================================================

        formatTime(value) {

            if (!value) {

                return '-'

            }

            const [hours, minutes] = value.split(':')

            const hour = Number(hours)

            const period = hour >= 12 ? 'PM' : 'AM'

            const displayHour = hour % 12 || 12

            return `${displayHour}:${minutes} ${period}`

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

.occupancy-progress {

    height: 14px;

}

.slot-progress {

    height: 8px;

}

.capacity-cell {

    min-width: 125px;

}

.schedule-cell {

    min-width: 145px;

}

.action-buttons {

    min-width: 175px;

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
