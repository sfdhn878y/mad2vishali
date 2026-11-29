
<template>

    <div class="min-vh-100">

        <Navbar role="Examiner" />

        <div class="d-flex flex-column flex-md-row">

            <Sidebar role="Examiner" />

            <main class="gradex-content">

                <h2 class="gradex-page-title">
                    Manage Slots
                </h2>

                <p class="text-muted mb-4">
                    Create and manage slots for your assigned examinations.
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

                <!-- Examination Selection -->

                <div class="card gradex-card p-4 mb-4">

                    <label class="form-label fw-semibold">
                        Select Examination
                    </label>

                    <select
                        class="form-select"
                        v-model="selectedExamId"
                        @change="changeExamination"
                        :disabled="loadingExams || saving"
                    >

                        <option value="">
                            Select an examination
                        </option>

                        <option
                            v-for="exam in examinations"
                            :key="exam.id"
                            :value="exam.id"
                        >

                            {{ exam.exam_name }} -
                            {{ exam.course_name }}

                        </option>

                    </select>

                    <p
                        v-if="loadingExams"
                        class="text-muted mt-3 mb-0"
                    >
                        Loading examinations...
                    </p>

                    <p
                        v-if="!loadingExams && examinations.length === 0"
                        class="text-muted mt-3 mb-0"
                    >
                        No assigned examinations available.
                    </p>

                    <button
                        v-if="loadExamsFailed"
                        class="btn btn-outline-primary btn-sm mt-3"
                        @click="loadExaminations"
                    >
                        Retry
                    </button>

                </div>

                <!-- Slot Information -->

                <div v-if="slotData">

                    <!-- Examination Information -->

                    <div class="card gradex-card p-4 mb-4">

                        <h5 class="text-primary mb-3">
                            {{ slotData.exam_name }}
                        </h5>

                        <div class="row g-3">

                            <div class="col-md-4">

                                <small class="text-muted">
                                    Examination Duration
                                </small>

                                <p class="fw-semibold mb-0">
                                    {{ slotData.duration }} minutes
                                </p>

                            </div>

                            <div class="col-md-4">

                                <small class="text-muted">
                                    Examination Start Date
                                </small>

                                <p class="fw-semibold mb-0">
                                    {{ formatDate(
                                        slotData.exam_start_date
                                    ) }}
                                </p>

                            </div>

                            <div class="col-md-4">

                                <small class="text-muted">
                                    Examination End Date
                                </small>

                                <p class="fw-semibold mb-0">
                                    {{ formatDate(
                                        slotData.exam_end_date
                                    ) }}
                                </p>

                            </div>

                        </div>

                        <div
                            class="alert mt-3 mb-0"
                            :class="slotData.can_create_slots
                                ? 'alert-success'
                                : 'alert-warning'"
                        >

                            {{ slotData.slot_creation_message }}

                        </div>

                    </div>

                    <!-- Statistics -->

                    <div class="row g-3 mb-4">

                        <div
                            v-for="stat in statistics"
                            :key="stat.title"
                            class="col-sm-6 col-lg-3"
                        >

                            <div class="card gradex-card p-4 h-100">

                                <p class="text-muted mb-2">
                                    {{ stat.title }}
                                </p>

                                <h3
                                    class="mb-0"
                                    :class="stat.color"
                                >
                                    {{ stat.value }}
                                </h3>

                            </div>

                        </div>

                    </div>

                    <!-- Search and Add Slot -->

                    <div class="card gradex-card p-3 mb-4">

                        <div class="row g-3 align-items-center">

                            <div class="col-md-6">

                                <input
                                    type="text"
                                    class="form-control"
                                    v-model="search"
                                    placeholder="Search by date, time or status..."
                                >

                            </div>

                            <div class="col-md-3">

                                <select
                                    class="form-select"
                                    v-model="statusFilter"
                                >

                                    <option value="All">
                                        All Status
                                    </option>

                                    <option value="Available">
                                        Available
                                    </option>

                                    <option value="Full">
                                        Full
                                    </option>

                                </select>

                            </div>

                            <div class="col-md-3">

                                <button
                                    class="btn btn-gradex w-100"
                                    @click="openCreateForm"
                                    :disabled="!slotData.can_create_slots
                                        || saving || loadingSlots"
                                >
                                    + Create Slot
                                </button>

                            </div>

                        </div>

                    </div>

                    <!-- Create / Edit Slot Form -->

                    <div
                        v-if="showForm"
                        class="card gradex-card p-4 mb-4"
                    >

                        <h5 class="mb-4">

                            {{ isEditing
                                ? 'Edit Examination Slot'
                                : 'Create Examination Slot' }}

                        </h5>

                        <form @submit.prevent="saveSlot">

                            <div class="row g-3">

                                <!-- Slot Date -->

                                <div class="col-md-6">

                                    <label class="form-label">
                                        Slot Date
                                    </label>

                                    <input
                                        type="date"
                                        class="form-control"
                                        v-model="form.slot_date"
                                        :min="slotData.exam_start_date"
                                        :max="slotData.exam_end_date"
                                        required
                                    >

                                </div>

                                <!-- Capacity -->

                                <div class="col-md-6">

                                    <label class="form-label">
                                        Capacity
                                    </label>

                                    <input
                                        type="number"
                                        class="form-control"
                                        v-model.number="form.capacity"
                                        min="1"
                                        step="1"
                                        required
                                    >

                                </div>

                                <!-- Start Time -->

                                <div class="col-md-6">

                                    <label class="form-label">
                                        Start Time (IST)
                                    </label>

                                    <input
                                        type="time"
                                        class="form-control"
                                        v-model="form.slot_time"
                                        @input="calculateEndTime"
                                        required
                                    >

                                </div>

                                <!-- End Time -->

                                <div class="col-md-6">

                                    <label class="form-label">
                                        End Time (IST)
                                    </label>

                                    <input
                                        type="time"
                                        class="form-control"
                                        v-model="form.end_time"
                                        readonly
                                    >

                                    <small class="text-muted">

                                        Automatically calculated using
                                        {{ slotData.duration }} minutes.

                                    </small>

                                </div>

                                <!-- Meeting Link -->

                                <div class="col-12">

                                    <label class="form-label">
                                        Meeting Link (Optional)
                                    </label>

                                    <input
                                        type="url"
                                        class="form-control"
                                        v-model.trim="form.meeting_link"
                                        maxlength="500"
                                        placeholder="https://..."
                                    >

                                    <small class="text-muted">

                                        Leave empty for offline examinations.

                                    </small>

                                </div>

                            </div>

                            <!-- Form Buttons -->

                            <div class="d-flex gap-2 mt-4">

                                <button
                                    type="submit"
                                    class="btn btn-gradex"
                                    :disabled="saving
                                        || !form.end_time
                                        || !slotData.can_create_slots"
                                >

                                    {{ saving
                                        ? 'Saving...'
                                        : isEditing
                                            ? 'Update Slot'
                                            : 'Create Slot' }}

                                </button>

                                <button
                                    type="button"
                                    class="btn btn-outline-secondary"
                                    @click="closeForm"
                                    :disabled="saving"
                                >
                                    Cancel
                                </button>

                            </div>

                        </form>

                    </div>

                    <!-- Existing Slots -->

                    <div class="card gradex-card p-4">

                        <div class="d-flex justify-content-between
                                    align-items-center mb-3">

                            <h5 class="mb-0">
                                Existing Slots
                            </h5>

                            <button
                                class="btn btn-outline-primary btn-sm"
                                @click="loadSlots"
                                :disabled="loadingSlots || saving"
                            >
                                Refresh
                            </button>

                        </div>

                        <div class="table-responsive">

                            <table
                                class="table gradex-table
                                       table-hover align-middle"
                            >

                                <thead>

                                    <tr>

                                        <th>S.No.</th>

                                        <th>Date</th>

                                        <th>Start Time</th>

                                        <th>End Time</th>

                                        <th>Capacity</th>

                                        <th>Booked</th>

                                        <th>Available</th>

                                        <th>Meeting Link</th>

                                        <th>Status</th>

                                        <th>Actions</th>

                                    </tr>

                                </thead>

                                <tbody>

                                    <tr
                                        v-for="(slot, index)
                                            in filteredSlots"
                                        :key="slot.id"
                                    >

                                        <td>{{ index + 1 }}</td>

                                        <td>
                                            {{ formatDate(slot.slot_date) }}
                                        </td>

                                        <td>
                                            {{ formatTime(slot.slot_time) }}
                                        </td>

                                        <td>
                                            {{ formatTime(slot.end_time) }}
                                        </td>

                                        <td>{{ slot.capacity }}</td>

                                        <td>{{ slot.booked_count }}</td>

                                        <td class="text-success fw-semibold">
                                            {{ slot.available_seats }}
                                        </td>

                                        <td>

                                            <a
                                                v-if="isValidMeetingLink(
                                                    slot.meeting_link
                                                )"
                                                :href="slot.meeting_link"
                                                target="_blank"
                                                rel="noopener noreferrer"
                                            >
                                                Open Link
                                            </a>

                                            <span
                                                v-else
                                                class="text-muted"
                                            >
                                                -
                                            </span>

                                        </td>

                                        <td>

                                            <span
                                                class="badge"
                                                :class="statusClass(
                                                    slot.status
                                                )"
                                            >
                                                {{ slot.status }}
                                            </span>

                                        </td>

                                        <td>

                                            <div
                                                class="d-flex gap-2"
                                                v-if="slot.can_modify"
                                            >

                                                <button
                                                    class="btn
                                                        btn-outline-primary
                                                        btn-sm"
                                                    @click="openEditForm(slot)"
                                                    :disabled="saving
                                                        || loadingSlots"
                                                >
                                                    Edit
                                                </button>

                                                <button
                                                    class="btn
                                                        btn-outline-danger
                                                        btn-sm"
                                                    @click="deleteSlot(slot)"
                                                    :disabled="saving
                                                        || loadingSlots"
                                                >
                                                    Delete
                                                </button>

                                            </div>

                                            <small
                                                v-else
                                                class="text-muted"
                                                :title="
                                                    slot.modification_message
                                                "
                                            >
                                                Locked
                                            </small>

                                        </td>

                                    </tr>

                                    <!-- Empty Table -->

                                    <tr v-if="filteredSlots.length === 0">

                                        <td
                                            colspan="10"
                                            class="text-center
                                                   text-muted py-4"
                                        >

                                            {{ slots.length === 0
                                                ? 'No slots created yet.'
                                                : 'No matching slots found.' }}

                                        </td>

                                    </tr>

                                </tbody>

                            </table>

                        </div>

                    </div>

                </div>

                <!-- Loading -->

                <div
                    v-if="loadingSlots"
                    class="alert alert-info mt-3"
                >
                    Loading examination slots...
                </div>

                <!-- Slot Loading Failure -->

                <div
                    v-if="loadSlotsFailed && !loadingSlots"
                    class="card gradex-card p-4 text-center"
                >

                    <p class="text-muted">
                        Unable to load examination slots.
                    </p>

                    <button
                        class="btn btn-gradex"
                        @click="loadSlots"
                    >
                        Retry
                    </button>

                </div>

                <!-- No Examination Selected -->

                <div
                    v-if="!selectedExamId && !loadingExams"
                    class="card gradex-card p-5 text-center"
                >

                    <h5>Select an Examination</h5>

                    <p class="text-muted mb-0">

                        Choose an assigned examination to
                        view and manage its slots.

                    </p>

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

    name: 'ManageSlots',

    components: {
        Navbar,
        Sidebar
    },

    data() {

        return {

            examinations: [],

            selectedExamId: '',

            slotData: null,

            search: '',

            statusFilter: 'All',

            loadingExams: false,

            loadingSlots: false,

            loadExamsFailed: false,

            loadSlotsFailed: false,

            saving: false,

            showForm: false,

            isEditing: false,

            editingId: null,

            successMessage: '',

            errorMessage: '',

            slotRequestId: 0,

            form: {

                slot_date: '',

                slot_time: '',

                end_time: '',

                capacity: 1,

                meeting_link: ''

            }

        }

    },

    computed: {

        // Retrieve slots from API response

        slots() {

            return this.slotData?.slots || []

        },


        // Calculate slot statistics

        statistics() {

            const totalCapacity = this.slots.reduce(

                (total, slot) => total + slot.capacity,

                0

            )

            const totalBooked = this.slots.reduce(

                (total, slot) => total + slot.booked_count,

                0

            )

            const availableSeats = this.slots.reduce(

                (total, slot) => total + slot.available_seats,

                0

            )

            return [

                {
                    title: 'Total Slots',
                    value: this.slots.length,
                    color: 'text-primary'
                },

                {
                    title: 'Total Capacity',
                    value: totalCapacity,
                    color: 'text-info'
                },

                {
                    title: 'Booked Seats',
                    value: totalBooked,
                    color: 'text-warning'
                },

                {
                    title: 'Available Seats',
                    value: availableSeats,
                    color: 'text-success'
                }

            ]

        },


        // Search and Filter Slots

        filteredSlots() {

            const keyword = this.search.trim().toLowerCase()

            return this.slots.filter(slot => {

                const matchesSearch =

                    slot.slot_date.includes(keyword) ||

                    this.formatDate(slot.slot_date)
                        .includes(keyword) ||

                    slot.slot_time.includes(keyword) ||

                    slot.end_time.includes(keyword) ||

                    slot.status.toLowerCase()
                        .includes(keyword)

                const matchesStatus =

                    this.statusFilter === 'All' ||

                    slot.status === this.statusFilter

                return matchesSearch && matchesStatus

            })

        }

    },

    mounted() {

        this.loadExaminations()

    },

    methods: {

        // Handle API Errors

        handleError(error, defaultMessage) {

            const status = error.response?.status

            if (
                status === 401 ||
                status === 403 ||
                status === 422
            ) {

                sessionStorage.removeItem('token')

                sessionStorage.removeItem('role')

                this.$router.push('/')

                return

            }

            this.errorMessage =

                error.response?.data?.message ||

                defaultMessage

        },


        // Retrieve Assigned Examinations

        async loadExaminations() {

            this.loadingExams = true

            this.loadExamsFailed = false

            this.errorMessage = ''

            try {

                const response = await api.get(

                    '/examiner/examinations'

                )

                this.examinations = response.data

                // Check query parameter

                const requestedExamId = Number(

                    this.$route.query.exam_id

                )

                const requestedExam = this.examinations.find(

                    exam => exam.id === requestedExamId

                )

                if (requestedExam) {

                    this.selectedExamId = requestedExam.id

                    await this.loadSlots()

                }

                else if (this.examinations.length === 1) {

                    this.selectedExamId =

                        this.examinations[0].id

                    await this.loadSlots()

                }

            }

            catch (error) {

                this.loadExamsFailed = true

                this.handleError(

                    error,

                    'Unable to load assigned examinations.'

                )

            }

            finally {

                this.loadingExams = false

            }

        },


        // Change Selected Examination

        async changeExamination() {

            this.closeForm()

            this.slotData = null

            this.search = ''

            this.statusFilter = 'All'

            this.successMessage = ''

            this.errorMessage = ''

            this.loadSlotsFailed = false

            await this.loadSlots()

        },


        // Retrieve Examination Slots

        async loadSlots() {

            const requestId = ++this.slotRequestId

            if (!this.selectedExamId) {

                this.slotData = null

                this.loadingSlots = false

                return

            }

            this.loadingSlots = true

            this.loadSlotsFailed = false

            this.errorMessage = ''

            try {

                const response = await api.get(

                    `/examiner/examinations/${this.selectedExamId}/slots`

                )

                if (requestId !== this.slotRequestId) {

                    return

                }

                this.slotData = response.data

                if (!this.slotData.can_create_slots) {

                    this.closeForm()

                }

            }

            catch (error) {

                if (requestId !== this.slotRequestId) {

                    return

                }

                this.slotData = null

                this.loadSlotsFailed = true

                this.closeForm()

                this.handleError(

                    error,

                    'Unable to load examination slots.'

                )

            }

            finally {

                if (requestId === this.slotRequestId) {

                    this.loadingSlots = false

                }

            }

        },


        // Reset Form

        resetForm() {

            this.form = {

                slot_date: '',

                slot_time: '',

                end_time: '',

                capacity: 1,

                meeting_link: ''

            }

        },


        // Open Create Form

        openCreateForm() {

            if (!this.slotData?.can_create_slots) {

                this.errorMessage =

                    'Slot creation is currently unavailable.'

                return

            }

            this.resetForm()

            this.isEditing = false

            this.editingId = null

            this.successMessage = ''

            this.errorMessage = ''

            this.form.slot_date =

                this.slotData.exam_start_date

            this.showForm = true

        },


        // Open Edit Form

        openEditForm(slot) {

            if (!slot.can_modify) {

                this.errorMessage =

                    slot.modification_message

                return

            }

            this.isEditing = true

            this.editingId = slot.id

            this.successMessage = ''

            this.errorMessage = ''

            this.form = {

                slot_date: slot.slot_date,

                slot_time: this.formatTime(slot.slot_time),

                end_time: this.formatTime(slot.end_time),

                capacity: slot.capacity,

                meeting_link: slot.meeting_link || ''

            }

            this.showForm = true

            window.scrollTo({

                top: 0,

                behavior: 'smooth'

            })

        },


        // Close Form

        closeForm() {

            this.showForm = false

            this.isEditing = false

            this.editingId = null

            this.resetForm()

        },


        // Automatically Calculate End Time

        calculateEndTime() {

            this.form.end_time = ''

            this.errorMessage = ''

            if (!this.form.slot_time || !this.slotData) {

                return

            }

            const [hours, minutes] =

                this.form.slot_time.split(':').map(Number)

            const startMinutes = hours * 60 + minutes

            const endMinutes =

                startMinutes + this.slotData.duration

            // Slots cannot extend to the next day

            if (endMinutes >= 1440) {

                this.errorMessage =

                    'Slot cannot extend past midnight.'

                return

            }

            const endHours = Math.floor(endMinutes / 60)

            const remainingMinutes = endMinutes % 60

            this.form.end_time =

                String(endHours).padStart(2, '0') +

                ':' +

                String(remainingMinutes).padStart(2, '0')

        },


        // Validate Meeting Link

        isValidMeetingLink(value) {

            if (!value) {

                return false

            }

            try {

                const url = new URL(value)

                return (

                    url.protocol === 'http:' ||

                    url.protocol === 'https:'

                ) && Boolean(url.hostname)

            }

            catch {

                return false

            }

        },


        // Create or Update Slot

        async saveSlot() {

            if (this.saving || !this.slotData) {

                return

            }

            this.successMessage = ''

            this.errorMessage = ''

            if (!this.slotData.can_create_slots) {

                this.errorMessage =

                    'Slot modification is currently unavailable.'

                return

            }

            if (
                !this.form.slot_date ||
                !this.form.slot_time ||
                !this.form.end_time
            ) {

                this.errorMessage =

                    'Enter a valid slot date and time.'

                return

            }

            if (

                this.form.slot_date <
                    this.slotData.exam_start_date ||

                this.form.slot_date >
                    this.slotData.exam_end_date

            ) {

                this.errorMessage =

                    'Slot date must be within the examination period.'

                return

            }

            if (

                !Number.isInteger(this.form.capacity) ||

                this.form.capacity <= 0

            ) {

                this.errorMessage =

                    'Capacity must be a positive integer.'

                return

            }

            if (

                this.form.meeting_link &&

                !this.isValidMeetingLink(this.form.meeting_link)

            ) {

                this.errorMessage =

                    'Enter a valid HTTP or HTTPS meeting link.'

                return

            }

            const payload = {

                slot_date: this.form.slot_date,

                slot_time: this.form.slot_time,

                end_time: this.form.end_time,

                capacity: this.form.capacity,

                meeting_link: this.form.meeting_link

            }

            this.saving = true

            try {

                let response

                if (this.isEditing) {

                    response = await api.put(

                        `/examiner/slots/${this.editingId}`,

                        payload

                    )

                }

                else {

                    response = await api.post(

                        `/examiner/examinations/${this.selectedExamId}/slots`,

                        payload

                    )

                }

                this.successMessage = response.data.message

                this.closeForm()

                await this.loadSlots()

            }

            catch (error) {

                this.handleError(

                    error,

                    'Unable to save examination slot.'

                )

            }

            finally {

                this.saving = false

            }

        },


        // Delete Slot

        async deleteSlot(slot) {

            if (this.saving || !slot.can_modify) {

                return

            }

            const confirmed = window.confirm(

                `Delete the slot on ${this.formatDate(slot.slot_date)} ` +

                `at ${this.formatTime(slot.slot_time)}?`

            )

            if (!confirmed) {

                return

            }

            this.saving = true

            this.successMessage = ''

            this.errorMessage = ''

            try {

                const response = await api.delete(

                    `/examiner/slots/${slot.id}`

                )

                this.successMessage = response.data.message

                this.closeForm()

                await this.loadSlots()

            }

            catch (error) {

                this.handleError(

                    error,

                    'Unable to delete examination slot.'

                )

            }

            finally {

                this.saving = false

            }

        },


        // Format Date

        formatDate(value) {

            if (!value) {

                return '-'

            }

            const [year, month, day] = value.split('-')

            return `${day}/${month}/${year}`

        },


        // Format Time

        formatTime(value) {

            return value ? value.substring(0, 5) : '-'

        },


        // Slot Status Colour

        statusClass(status) {

            if (status === 'Available') {

                return 'bg-success'

            }

            if (status === 'Full') {

                return 'bg-danger'

            }

            return 'bg-secondary'

        }

    }

}

</script>
