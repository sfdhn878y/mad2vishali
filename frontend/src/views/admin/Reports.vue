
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
                            Reports and Statistics
                        </h2>

                        <p class="text-muted mb-0">
                            Monitor examination activity and platform performance.
                        </p>

                    </div>

                    <button
                        class="btn btn-outline-primary"
                        :disabled="loading"
                        @click="loadReport"
                    >
                        Refresh
                    </button>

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


                <!-- Platform Statistics -->

                <div class="row g-3 mb-4">

                    <div
                        v-for="stat in overviewCards"
                        :key="stat.title"
                        class="col-6 col-md-4 col-xl-2"
                    >

                        <div class="card gradex-card p-3 h-100">

                            <small class="text-muted">
                                {{ stat.title }}
                            </small>

                            <h3 class="mt-2 mb-0">
                                {{ stat.value }}
                            </h3>

                        </div>

                    </div>

                </div>


                <!-- Report Navigation -->

                <div class="card gradex-card p-3 mb-4">

                    <div class="d-flex flex-wrap gap-2">

                        <button
                            v-for="tab in tabs"
                            :key="tab.id"
                            class="btn"
                            :class="
                                activeTab === tab.id
                                    ? 'btn-gradex'
                                    : 'btn-outline-secondary'
                            "
                            @click="changeTab(tab.id)"
                        >

                            {{ tab.label }}

                        </button>

                    </div>

                </div>


                <!-- Loading State -->

                <div v-if="loading" class="alert alert-info">

                    Loading report data...

                </div>


                <!-- Failed Request -->

                <div
                    v-else-if="loadFailed"
                    class="card gradex-card p-5 text-center"
                >

                    <h5>Unable to Load Report</h5>

                    <button
                        class="btn btn-gradex align-self-center mt-3"
                        @click="loadReport"
                    >
                        Retry
                    </button>

                </div>


                <!-- ====================================== -->
                <!-- OVERVIEW REPORT -->
                <!-- ====================================== -->

                <section v-else-if="activeTab === 'overview'">

                    <div class="row g-3 mb-4">

                        <!-- Platform Performance -->

                        <div class="col-lg-6">

                            <div class="card gradex-card p-4 h-100">

                                <h5 class="mb-4">
                                    Platform Performance
                                </h5>

                                <div
                                    v-for="metric in performanceMetrics"
                                    :key="metric.title"
                                    class="mb-4"
                                >

                                    <div class="d-flex
                                                justify-content-between mb-2">

                                        <span>{{ metric.title }}</span>

                                        <strong>
                                            {{ formatPercentage(metric.value) }}
                                        </strong>

                                    </div>

                                    <div class="progress">

                                        <div
                                            class="progress-bar"
                                            :class="metric.color"
                                            :style="{
                                                width: progressWidth(metric.value)
                                            }"
                                        ></div>

                                    </div>

                                </div>

                            </div>

                        </div>


                        <!-- Booking Distribution -->

                        <div class="col-lg-6">

                            <div class="card gradex-card p-4 h-100">

                                <h5 class="mb-4">
                                    Booking Distribution
                                </h5>

                                <div class="text-center mb-4">

                                    <div
                                        class="donut-chart mx-auto"
                                        :style="{
                                            background: bookingChartBackground
                                        }"
                                    >

                                        <div class="donut-center">

                                            <h3 class="mb-0">

                                                {{ overview.total_bookings || 0 }}

                                            </h3>

                                            <small class="text-muted">
                                                Bookings
                                            </small>

                                        </div>

                                    </div>

                                </div>

                                <div
                                    v-for="item in bookingDistribution"
                                    :key="item.label"
                                    class="d-flex align-items-center
                                           justify-content-between mb-2"
                                >

                                    <div class="d-flex align-items-center gap-2">

                                        <span
                                            class="legend-dot"
                                            :style="{
                                                backgroundColor: item.color
                                            }"
                                        ></span>

                                        {{ item.label }}

                                    </div>

                                    <strong>

                                        {{ item.value }}

                                        ({{ formatPercentage(
                                            percentage(
                                                item.value,
                                                overview.total_bookings
                                            )
                                        ) }})

                                    </strong>

                                </div>

                            </div>

                        </div>

                    </div>


                    <!-- Examination Statistics -->

                    <div class="card gradex-card p-4 mb-4">

                        <h5 class="mb-3">
                            Examination Statistics
                        </h5>

                        <div class="row g-3">

                            <div
                                v-for="item in examinationStatistics"
                                :key="item.label"
                                class="col-6 col-lg-3"
                            >

                                <div class="summary-box">

                                    <small class="text-muted">
                                        {{ item.label }}
                                    </small>

                                    <h4
                                        class="mt-2 mb-0"
                                        :class="item.color"
                                    >
                                        {{ item.value }}
                                    </h4>

                                </div>

                            </div>

                        </div>

                    </div>


                    <!-- Published Result Performance -->

                    <div class="card gradex-card p-4 mb-4">

                        <h5 class="mb-3">
                            Published Result Performance
                        </h5>

                        <div class="row g-3">

                            <div
                                v-for="item in resultPerformanceCards"
                                :key="item.label"
                                class="col-6 col-lg-3"
                            >

                                <div class="summary-box">

                                    <small class="text-muted">
                                        {{ item.label }}
                                    </small>

                                    <h4 class="mt-2 mb-0">
                                        {{ item.value }}
                                    </h4>

                                </div>

                            </div>

                        </div>

                    </div>

                </section>


                <!-- ====================================== -->
                <!-- COURSE REPORT -->
                <!-- ====================================== -->

                <section v-else-if="activeTab === 'courses'">

                    <div class="card gradex-card p-4 mb-4">

                        <h5 class="mb-3">
                            Course-wise Performance
                        </h5>

                        <div v-if="!courses.length"
                             class="text-muted text-center py-4">

                            No courses available.

                        </div>

                        <div
                            v-for="course in courses"
                            :key="course.course_id"
                            class="mb-4"
                        >

                            <div class="d-flex flex-wrap
                                        justify-content-between mb-2">

                                <strong>

                                    {{ course.course_code }}

                                    -

                                    {{ course.course_name }}

                                </strong>

                                <span>

                                    {{ formatPercentage(
                                        course.performance?.average_percentage
                                    ) }}

                                </span>

                            </div>

                            <div class="progress">

                                <div
                                    class="progress-bar bg-success"
                                    :style="{
                                        width: progressWidth(
                                            course.performance?.average_percentage
                                        )
                                    }"
                                ></div>

                            </div>

                            <small class="text-muted">

                                {{ course.performance?.published_results || 0 }}

                                published results

                            </small>

                        </div>

                    </div>


                    <!-- Course Report Table -->

                    <div class="card gradex-card p-4">

                        <h5 class="mb-3">
                            Course Statistics
                        </h5>

                        <div class="table-responsive">

                            <table class="table table-hover gradex-table">

                                <thead>

                                    <tr>

                                        <th>Course</th>

                                        <th>Status</th>

                                        <th>Exams</th>

                                        <th>Completed Exams</th>

                                        <th>Students</th>

                                        <th>Bookings</th>

                                        <th>Capacity Utilization</th>

                                        <th>Average Score</th>

                                    </tr>

                                </thead>

                                <tbody>

                                    <tr
                                        v-for="course in courses"
                                        :key="course.course_id"
                                    >

                                        <td>

                                            <strong>
                                                {{ course.course_name }}
                                            </strong>

                                            <div class="small text-muted">
                                                {{ course.course_code }}
                                            </div>

                                        </td>

                                        <td>

                                            <span
                                                class="badge"
                                                :class="statusClass(
                                                    course.course_status
                                                )"
                                            >

                                                {{ course.course_status }}

                                            </span>

                                        </td>

                                        <td>
                                            {{ course.total_examinations }}
                                        </td>

                                        <td>
                                            {{ course.completed_examinations }}
                                        </td>

                                        <td>
                                            {{ course.unique_students }}
                                        </td>

                                        <td>
                                            {{ course.total_bookings }}
                                        </td>

                                        <td>

                                            {{ formatPercentage(
                                                course.capacity_utilization
                                            ) }}

                                        </td>

                                        <td>

                                            {{ formatPercentage(
                                                course.performance?.average_percentage
                                            ) }}

                                        </td>

                                    </tr>

                                    <tr v-if="!courses.length">

                                        <td colspan="8"
                                            class="text-center text-muted py-4">

                                            No course records found.

                                        </td>

                                    </tr>

                                </tbody>

                            </table>

                        </div>

                    </div>

                </section>


                <!-- ====================================== -->
                <!-- EXAMINER REPORT -->
                <!-- ====================================== -->

                <section v-else-if="activeTab === 'examiners'">

                    <!-- Most Active Examiner -->

                    <div
                        v-if="mostActiveExaminer"
                        class="card gradex-card p-4 mb-4"
                    >

                        <small class="text-muted">
                            Most Active Examiner
                        </small>

                        <h4 class="mt-2">

                            {{ mostActiveExaminer.examiner_name }}

                        </h4>

                        <p class="text-muted mb-3">

                            {{ mostActiveExaminer.department || '-' }}

                        </p>

                        <div class="row g-3">

                            <div class="col-6 col-md-4">

                                <div class="summary-box">

                                    <small>Submitted Evaluations</small>

                                    <h4 class="text-success mt-2 mb-0">

                                        {{ mostActiveExaminer.submitted_evaluations }}

                                    </h4>

                                </div>

                            </div>

                            <div class="col-6 col-md-4">

                                <div class="summary-box">

                                    <small>Completed Bookings</small>

                                    <h4 class="mt-2 mb-0">

                                        {{ mostActiveExaminer.completed_bookings }}

                                    </h4>

                                </div>

                            </div>

                            <div class="col-6 col-md-4">

                                <div class="summary-box">

                                    <small>Evaluation Completion</small>

                                    <h4 class="mt-2 mb-0">

                                        {{ formatPercentage(
                                            mostActiveExaminer.evaluation_completion_rate
                                        ) }}

                                    </h4>

                                </div>

                            </div>

                        </div>

                    </div>


                    <!-- Examiner Activity Chart -->

                    <div class="card gradex-card p-4 mb-4">

                        <h5 class="mb-3">
                            Examiner Activity
                        </h5>

                        <div
                            v-for="examiner in examiners"
                            :key="examiner.examiner_id"
                            class="mb-3"
                        >

                            <div class="d-flex
                                        justify-content-between mb-2">

                                <span>

                                    {{ examiner.examiner_name }}

                                </span>

                                <strong>

                                    {{ examiner.submitted_evaluations }}

                                </strong>

                            </div>

                            <div class="progress">

                                <div
                                    class="progress-bar report-bar"
                                    :style="{
                                        width: progressWidth(
                                            percentage(
                                                examiner.submitted_evaluations,
                                                maximumExaminerEvaluations
                                            )
                                        )
                                    }"
                                ></div>

                            </div>

                        </div>

                        <p v-if="!examiners.length"
                           class="text-muted mb-0">

                            No examiners available.

                        </p>

                    </div>


                    <!-- Examiner Report Table -->

                    <div class="card gradex-card p-4">

                        <h5 class="mb-3">
                            Examiner Statistics
                        </h5>

                        <div class="table-responsive">

                            <table class="table table-hover gradex-table">

                                <thead>

                                    <tr>

                                        <th>Examiner</th>

                                        <th>Department</th>

                                        <th>Assigned Exams</th>

                                        <th>Slots</th>

                                        <th>Completed Bookings</th>

                                        <th>Submitted Evaluations</th>

                                        <th>Pending</th>

                                        <th>Completion Rate</th>

                                    </tr>

                                </thead>

                                <tbody>

                                    <tr
                                        v-for="examiner in examiners"
                                        :key="examiner.examiner_id"
                                    >

                                        <td>

                                            <strong>
                                                {{ examiner.examiner_name }}
                                            </strong>

                                            <div class="small text-muted">
                                                {{ examiner.email }}
                                            </div>

                                            <span
                                                v-if="examiner.is_blocked"
                                                class="badge bg-danger"
                                            >
                                                Blocked
                                            </span>

                                        </td>

                                        <td>
                                            {{ examiner.department || '-' }}
                                        </td>

                                        <td>
                                            {{ examiner.assigned_examinations }}
                                        </td>

                                        <td>
                                            {{ examiner.total_slots }}
                                        </td>

                                        <td>
                                            {{ examiner.completed_bookings }}
                                        </td>

                                        <td class="text-success">

                                            {{ examiner.submitted_evaluations }}

                                        </td>

                                        <td class="text-warning">

                                            {{ examiner.pending_evaluations }}

                                        </td>

                                        <td>

                                            {{ formatPercentage(
                                                examiner.evaluation_completion_rate
                                            ) }}

                                        </td>

                                    </tr>

                                    <tr v-if="!examiners.length">

                                        <td colspan="8"
                                            class="text-center text-muted py-4">

                                            No examiner records found.

                                        </td>

                                    </tr>

                                </tbody>

                            </table>

                        </div>

                    </div>

                </section>


                <!-- ====================================== -->
                <!-- STUDENT REPORT -->
                <!-- ====================================== -->

                <section v-else-if="activeTab === 'students'">

                    <div class="card gradex-card p-4 mb-4">

                        <h5 class="mb-3">
                            Student Performance Report
                        </h5>

                        <form
                            class="row g-2"
                            @submit.prevent="loadReport"
                        >

                            <div class="col-md-8">

                                <input
                                    type="text"
                                    class="form-control"
                                    v-model.trim="studentSearch"
                                    placeholder="Search student name, email or ID..."
                                    aria-label="Search students"
                                />

                            </div>

                            <div class="col-md-4 d-flex gap-2">

                                <button
                                    type="submit"
                                    class="btn btn-gradex"
                                >
                                    Search
                                </button>

                                <button
                                    type="button"
                                    class="btn btn-outline-secondary"
                                    @click="resetStudentSearch"
                                >
                                    Reset
                                </button>

                            </div>

                        </form>

                    </div>


                    <!-- Student Report Table -->

                    <div class="card gradex-card p-4">

                        <div class="d-flex flex-wrap
                                    justify-content-between mb-3">

                            <h5>Student Statistics</h5>

                            <small class="text-muted">

                                {{ matchingStudents }} student(s)

                            </small>

                        </div>

                        <p class="small text-muted">

                            Performance scores are calculated using
                            published results only.

                        </p>

                        <div class="table-responsive">

                            <table class="table table-hover gradex-table">

                                <thead>

                                    <tr>

                                        <th>Student</th>

                                        <th>Bookings</th>

                                        <th>Completed</th>

                                        <th>Cancelled</th>

                                        <th>Pending Evaluations</th>

                                        <th>Published Results</th>

                                        <th>Total Marks</th>

                                        <th>Average</th>

                                        <th>Overall</th>

                                    </tr>

                                </thead>

                                <tbody>

                                    <tr
                                        v-for="student in students"
                                        :key="student.student_id"
                                    >

                                        <td>

                                            <strong>

                                                {{ student.student_name }}

                                            </strong>

                                            <div class="small text-muted">

                                                ID: {{ student.student_id }}

                                            </div>

                                            <div class="small text-muted">

                                                {{ student.email }}

                                            </div>

                                            <span
                                                v-if="student.is_blocked"
                                                class="badge bg-danger"
                                            >
                                                Blocked
                                            </span>

                                        </td>

                                        <td>
                                            {{ student.total_bookings }}
                                        </td>

                                        <td>
                                            {{ student.completed_bookings }}
                                        </td>

                                        <td>
                                            {{ student.cancelled_bookings }}
                                        </td>

                                        <td>
                                            {{ student.pending_evaluations }}
                                        </td>

                                        <td>

                                            {{ student.performance?.published_results || 0 }}

                                        </td>

                                        <td>

                                            {{ formatMarks(
                                                student.performance
                                            ) }}

                                        </td>

                                        <td>

                                            {{ formatPercentage(
                                                student.performance?.average_percentage
                                            ) }}

                                        </td>

                                        <td>

                                            {{ formatPercentage(
                                                student.performance?.overall_percentage
                                            ) }}

                                        </td>

                                    </tr>

                                    <tr v-if="!students.length">

                                        <td colspan="9"
                                            class="text-center text-muted py-4">

                                            No matching students found.

                                        </td>

                                    </tr>

                                </tbody>

                            </table>

                        </div>

                    </div>

                </section>


                <!-- ====================================== -->
                <!-- BOOKING REPORT -->
                <!-- ====================================== -->

                <section v-else-if="activeTab === 'bookings'">

                    <div class="row g-3 mb-4">

                        <div
                            v-for="item in bookingCards"
                            :key="item.label"
                            class="col-6 col-lg-3"
                        >

                            <div class="card gradex-card p-3 h-100">

                                <small class="text-muted">

                                    {{ item.label }}

                                </small>

                                <h3 class="mt-2 mb-0">

                                    {{ item.value }}

                                </h3>

                            </div>

                        </div>

                    </div>


                    <!-- Slot Capacity Utilization -->

                    <div class="card gradex-card p-4 mb-4">

                        <h5 class="mb-3">
                            Overall Slot Capacity Utilization
                        </h5>

                        <div class="d-flex
                                    justify-content-between mb-2">

                            <span>

                                {{ bookingReport.occupied_seats || 0 }}

                                of

                                {{ bookingReport.total_capacity || 0 }}

                                seats occupied

                            </span>

                            <strong>

                                {{ formatPercentage(
                                    bookingReport.capacity_utilization
                                ) }}

                            </strong>

                        </div>

                        <div class="progress" style="height: 20px">

                            <div
                                class="progress-bar report-bar"
                                :style="{
                                    width: progressWidth(
                                        bookingReport.capacity_utilization
                                    )
                                }"
                            ></div>

                        </div>

                        <small class="text-muted mt-3">

                            Includes active and completed bookings
                            across all recorded slots.

                        </small>

                    </div>


                    <!-- Slot Report Table -->

                    <div class="card gradex-card p-4">

                        <h5 class="mb-3">
                            Slot-wise Utilization
                        </h5>

                        <div class="table-responsive">

                            <table class="table table-hover gradex-table">

                                <thead>

                                    <tr>

                                        <th>Examination</th>

                                        <th>Examiner</th>

                                        <th>Date</th>

                                        <th>Time</th>

                                        <th>Capacity</th>

                                        <th>Occupied</th>

                                        <th>Unused</th>

                                        <th>Utilization</th>

                                        <th>Status</th>

                                    </tr>

                                </thead>

                                <tbody>

                                    <tr
                                        v-for="slot in bookingReport.slots || []"
                                        :key="slot.slot_id"
                                    >

                                        <td>
                                            {{ slot.exam_name }}
                                        </td>

                                        <td>
                                            {{ slot.examiner_name }}
                                        </td>

                                        <td>
                                            {{ formatDate(slot.slot_date) }}
                                        </td>

                                        <td>
                                            {{ slot.slot_time?.slice(0, 5) || '-' }}
                                        </td>

                                        <td>
                                            {{ slot.capacity }}
                                        </td>

                                        <td>
                                            {{ slot.occupied_seats }}
                                        </td>

                                        <td>
                                            {{ slot.unused_seats }}
                                        </td>

                                        <td class="utilization-cell">

                                            <small>

                                                {{ formatPercentage(
                                                    slot.utilization_percentage
                                                ) }}

                                            </small>

                                            <div class="progress mt-1">

                                                <div
                                                    class="progress-bar"
                                                    :class="
                                                        slot.utilization_percentage >= 100
                                                            ? 'bg-warning'
                                                            : 'bg-success'
                                                    "
                                                    :style="{
                                                        width: progressWidth(
                                                            slot.utilization_percentage
                                                        )
                                                    }"
                                                ></div>

                                            </div>

                                        </td>

                                        <td>

                                            <span
                                                class="badge"
                                                :class="statusClass(slot.status)"
                                            >

                                                {{ slot.status }}

                                            </span>

                                        </td>

                                    </tr>

                                    <tr v-if="!bookingReport.slots?.length">

                                        <td colspan="9"
                                            class="text-center text-muted py-4">

                                            No slot records available.

                                        </td>

                                    </tr>

                                </tbody>

                            </table>

                        </div>

                    </div>

                </section>


                <!-- ====================================== -->
                <!-- MONTHLY REPORT -->
                <!-- ====================================== -->

                <section v-else-if="activeTab === 'monthly'">

                    <!-- Year Selection -->

                    <div class="card gradex-card p-4 mb-4">

                        <h5 class="mb-3">
                            Monthly Examination Activity
                        </h5>

                        <form
                            class="row g-2 align-items-end"
                            @submit.prevent="loadReport"
                        >

                            <div class="col-md-4">

                                <label
                                    class="form-label"
                                    for="reportYear"
                                >
                                    Report Year
                                </label>

                                <input
                                    id="reportYear"
                                    type="number"
                                    class="form-control"
                                    v-model.number="selectedYear"
                                    min="1900"
                                    max="9998"
                                    required
                                />

                            </div>

                            <div class="col-md-4">

                                <button
                                    type="submit"
                                    class="btn btn-gradex"
                                >

                                    Generate Report

                                </button>

                            </div>

                        </form>

                    </div>


                    <!-- Annual Summary -->

                    <div class="row g-3 mb-4">

                        <div
                            v-for="item in annualCards"
                            :key="item.label"
                            class="col-6 col-lg-4"
                        >

                            <div class="card gradex-card p-3 h-100">

                                <small class="text-muted">

                                    {{ item.label }}

                                </small>

                                <h3 class="mt-2 mb-0">

                                    {{ item.value }}

                                </h3>

                            </div>

                        </div>

                    </div>


                    <!-- Monthly Activity Chart -->

                    <div class="card gradex-card p-4 mb-4">

                        <h5 class="mb-4">

                            Monthly Booking Activity -

                            {{ monthlyReport.year || selectedYear }}

                        </h5>

                        <div class="d-flex flex-wrap gap-3 mb-3">

                            <div class="d-flex align-items-center gap-2">

                                <span class="legend-dot bg-primary"></span>

                                Total Bookings

                            </div>

                            <div class="d-flex align-items-center gap-2">

                                <span class="legend-dot bg-success"></span>

                                Completed Bookings

                            </div>

                        </div>

                        <div class="monthly-chart-scroll">

                            <div class="monthly-chart">

                                <div
                                    v-for="month in monthlyReport.months || []"
                                    :key="month.month"
                                    class="month-column"
                                >

                                    <div class="month-bars">

                                        <div
                                            class="month-bar bg-primary"
                                            :style="{
                                                height: progressWidth(
                                                    percentage(
                                                        month.total_bookings,
                                                        maximumMonthlyBookings
                                                    )
                                                )
                                            }"
                                            :title="
                                                `${month.month_name}: ${month.total_bookings} bookings`
                                            "
                                        ></div>

                                        <div
                                            class="month-bar bg-success"
                                            :style="{
                                                height: progressWidth(
                                                    percentage(
                                                        month.completed_bookings,
                                                        maximumMonthlyBookings
                                                    )
                                                )
                                            }"
                                            :title="
                                                `${month.month_name}: ${month.completed_bookings} completed`
                                            "
                                        ></div>

                                    </div>

                                    <small class="month-label">

                                        {{ month.month_name.slice(0, 3) }}

                                    </small>

                                </div>

                            </div>

                        </div>

                    </div>


                    <!-- Monthly Report Table -->

                    <div class="card gradex-card p-4">

                        <h5 class="mb-3">
                            Monthly Activity Details
                        </h5>

                        <div class="table-responsive">

                            <table class="table table-hover gradex-table">

                                <thead>

                                    <tr>

                                        <th>Month</th>

                                        <th>Scheduled Exams</th>

                                        <th>Conducted Exams</th>

                                        <th>Slots</th>

                                        <th>Bookings</th>

                                        <th>Completed</th>

                                        <th>Evaluated Students</th>

                                        <th>Pending Evaluations</th>

                                        <th>Most Active Examiner</th>

                                    </tr>

                                </thead>

                                <tbody>

                                    <tr
                                        v-for="month in monthlyReport.months || []"
                                        :key="month.month"
                                    >

                                        <td>
                                            {{ month.month_name }}
                                        </td>

                                        <td>
                                            {{ month.scheduled_examinations }}
                                        </td>

                                        <td>
                                            {{ month.conducted_examinations }}
                                        </td>

                                        <td>
                                            {{ month.total_slots }}
                                        </td>

                                        <td>
                                            {{ month.total_bookings }}
                                        </td>

                                        <td>
                                            {{ month.completed_bookings }}
                                        </td>

                                        <td>
                                            {{ month.evaluated_students }}
                                        </td>

                                        <td>
                                            {{ month.pending_evaluations }}
                                        </td>

                                        <td>

                                            <template v-if="month.most_active_examiner">

                                                <strong>

                                                    {{ month.most_active_examiner.examiner_name }}

                                                </strong>

                                                <div class="small text-muted">

                                                    {{ month.most_active_examiner.evaluated_bookings }}

                                                    evaluations

                                                </div>

                                            </template>

                                            <span v-else>-</span>

                                        </td>

                                    </tr>

                                </tbody>

                            </table>

                        </div>

                        <p class="small text-muted mb-0">

                            Monthly activity is grouped by scheduled
                            examination slot dates and reflects current
                            booking and evaluation statuses.

                        </p>

                    </div>

                </section>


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

    name: 'AdminReports',

    components: {

        Navbar,

        Sidebar

    },

    data() {

        return {

            activeTab: 'overview',

            tabs: [

                { id: 'overview', label: 'Overview' },

                { id: 'courses', label: 'Courses' },

                { id: 'examiners', label: 'Examiners' },

                { id: 'students', label: 'Students' },

                { id: 'bookings', label: 'Bookings' },

                { id: 'monthly', label: 'Monthly Reports' }

            ],

            overview: {},

            courses: [],

            examiners: [],

            mostActiveExaminer: null,

            students: [],

            matchingStudents: 0,

            studentSearch: '',

            bookingReport: {},

            monthlyReport: {},

            selectedYear: Number(

                new Intl.DateTimeFormat('en', {

                    year: 'numeric',

                    timeZone: 'Asia/Kolkata'

                }).format(new Date())

            ),

            loading: false,

            loadFailed: false,

            errorMessage: '',

            requestId: 0,

            componentActive: true

        }

    },


    computed: {

        // ==================================================
        // Overall Statistics Cards
        // ==================================================

        overviewCards() {

            return [

                {

                    title: 'Total Students',

                    value: this.overview.total_students ?? '-'

                },

                {

                    title: 'Total Examiners',

                    value: this.overview.total_examiners ?? '-'

                },

                {

                    title: 'Total Courses',

                    value: this.overview.total_courses ?? '-'

                },

                {

                    title: 'Total Examinations',

                    value: this.overview.total_examinations ?? '-'

                },

                {

                    title: 'Total Slots',

                    value: this.overview.total_slots ?? '-'

                },

                {

                    title: 'Total Bookings',

                    value: this.overview.total_bookings ?? '-'

                }

            ]

        },


        // ==================================================
        // Platform Performance Metrics
        // ==================================================

        performanceMetrics() {

            return [

                {

                    title: 'Examination Completion Rate',

                    value: this.overview.examination_completion_rate,

                    color: 'bg-primary'

                },

                {

                    title: 'Booking Completion Rate',

                    value: this.overview.booking_completion_rate,

                    color: 'bg-success'

                },

                {

                    title: 'Evaluation Completion Rate',

                    value: this.overview.evaluation_completion_rate,

                    color: 'bg-info'

                },

                {

                    title: 'Cancellation Rate',

                    value: this.overview.cancellation_rate,

                    color: 'bg-danger'

                }

            ]

        },


        // ==================================================
        // Booking Distribution
        // ==================================================

        bookingDistribution() {

            return [

                {

                    label: 'Booked',

                    value: this.overview.active_bookings || 0,

                    color: '#2563eb'

                },

                {

                    label: 'Completed',

                    value: this.overview.completed_bookings || 0,

                    color: '#198754'

                },

                {

                    label: 'Cancelled',

                    value: this.overview.cancelled_bookings || 0,

                    color: '#dc3545'

                }

            ]

        },


        // ==================================================
        // CSS Donut Chart
        // ==================================================

        bookingChartBackground() {

            const total = this.overview.total_bookings || 0

            if (!total) {

                return '#e5e7eb'

            }

            const booked =

                (this.overview.active_bookings || 0) / total * 100

            const completed =

                (this.overview.completed_bookings || 0) / total * 100

            const cancelled =

                (this.overview.cancelled_bookings || 0) / total * 100

            const completedEnd = booked + completed

            const cancelledEnd = Math.min(

                completedEnd + cancelled,

                100

            )

            return `conic-gradient(
                #2563eb 0% ${booked}%,
                #198754 ${booked}% ${completedEnd}%,
                #dc3545 ${completedEnd}% ${cancelledEnd}%,
                #e5e7eb ${cancelledEnd}% 100%
            )`

        },


        // ==================================================
        // Examination Statistics
        // ==================================================

        examinationStatistics() {

            return [

                {

                    label: 'Draft Examinations',

                    value: this.overview.draft_examinations ?? '-',

                    color: 'text-secondary'

                },

                {

                    label: 'Active Examinations',

                    value: this.overview.active_examinations ?? '-',

                    color: 'text-primary'

                },

                {

                    label: 'Completed Examinations',

                    value: this.overview.completed_examinations ?? '-',

                    color: 'text-success'

                },

                {

                    label: 'Published Examinations',

                    value: this.overview.published_examinations ?? '-',

                    color: 'text-success'

                },

                {

                    label: 'Available Slots',

                    value: this.overview.available_slots ?? '-',

                    color: 'text-primary'

                },

                {

                    label: 'Full Slots',

                    value: this.overview.full_slots ?? '-',

                    color: 'text-warning'

                },

                {

                    label: 'Evaluated Bookings',

                    value: this.overview.evaluated_bookings ?? '-',

                    color: 'text-success'

                },

                {

                    label: 'Pending Evaluations',

                    value: this.overview.pending_evaluations ?? '-',

                    color: 'text-warning'

                }

            ]

        },


        // ==================================================
        // Published Result Performance
        // ==================================================

        resultPerformanceCards() {

            const performance = this.overview.performance || {}

            return [

                {

                    label: 'Published Results',

                    value: performance.published_results ?? '-'

                },

                {

                    label: 'Average Percentage',

                    value: this.formatPercentage(

                        performance.average_percentage

                    )

                },

                {

                    label: 'Highest Percentage',

                    value: this.formatPercentage(

                        performance.highest_percentage

                    )

                },

                {

                    label: 'Lowest Percentage',

                    value: this.formatPercentage(

                        performance.lowest_percentage

                    )

                }

            ]

        },


        // ==================================================
        // Maximum Examiner Evaluations
        // ==================================================

        maximumExaminerEvaluations() {

            return Math.max(

                1,

                ...this.examiners.map(

                    examiner => examiner.submitted_evaluations || 0

                )

            )

        },


        // ==================================================
        // Booking Report Cards
        // ==================================================

        bookingCards() {

            return [

                {

                    label: 'Total Capacity',

                    value: this.bookingReport.total_capacity ?? '-'

                },

                {

                    label: 'Occupied Seats',

                    value: this.bookingReport.occupied_seats ?? '-'

                },

                {

                    label: 'Unused Seats',

                    value: this.bookingReport.unused_seats ?? '-'

                },

                {

                    label: 'Total Bookings',

                    value: this.bookingReport.total_bookings ?? '-'

                },

                {

                    label: 'Active Bookings',

                    value: this.bookingReport.active_bookings ?? '-'

                },

                {

                    label: 'Completed Bookings',

                    value: this.bookingReport.completed_bookings ?? '-'

                },

                {

                    label: 'Cancelled Bookings',

                    value: this.bookingReport.cancelled_bookings ?? '-'

                },

                {

                    label: 'Cancellation Rate',

                    value: this.formatPercentage(

                        this.bookingReport.cancellation_rate

                    )

                }

            ]

        },


        // ==================================================
        // Annual Summary Cards
        // ==================================================

        annualCards() {

            const summary = this.monthlyReport.annual_summary || {}

            return [

                {

                    label: 'Total Slots',

                    value: summary.total_slots ?? '-'

                },

                {

                    label: 'Total Bookings',

                    value: summary.total_bookings ?? '-'

                },

                {

                    label: 'Completed Bookings',

                    value: summary.completed_bookings ?? '-'

                },

                {

                    label: 'Cancelled Bookings',

                    value: summary.cancelled_bookings ?? '-'

                },

                {

                    label: 'Evaluated Bookings',

                    value: summary.evaluated_bookings ?? '-'

                },

                {

                    label: 'Pending Evaluations',

                    value: summary.pending_evaluations ?? '-'

                }

            ]

        },


        // ==================================================
        // Maximum Monthly Bookings
        // ==================================================

        maximumMonthlyBookings() {

            const months = this.monthlyReport.months || []

            return Math.max(

                1,

                ...months.map(

                    month => month.total_bookings || 0

                )

            )

        }

    },


    mounted() {

        this.loadReport()

    },


    beforeUnmount() {

        this.componentActive = false

        this.requestId++

    },


    methods: {

        // ==================================================
        // Change Report Tab
        // ==================================================

        changeTab(tabId) {

            if (this.activeTab === tabId) {

                return

            }

            this.activeTab = tabId

            this.loadReport()

        },


        // ==================================================
        // Load Selected Report
        // ==================================================

        async loadReport() {

            if (!this.componentActive) {

                return

            }

            const requestId = ++this.requestId

            const tab = this.activeTab

            this.loading = true

            this.loadFailed = false

            this.errorMessage = ''

            try {

                const params = {}

                if (tab === 'students' && this.studentSearch) {

                    params.search = this.studentSearch

                }

                if (tab === 'monthly') {

                    const year = Number(this.selectedYear)

                    if (

                        !Number.isInteger(year) ||

                        year < 1900 ||

                        year > 9998

                    ) {

                        this.errorMessage = 'Please enter a valid report year.'

                        return

                    }

                    params.year = year

                }

                const response = await api.get(

                    `/admin/reports/${tab}`,

                    { params }

                )

                if (

                    !this.componentActive ||

                    requestId !== this.requestId

                ) {

                    return

                }

                const data = response.data

                switch (tab) {

                    case 'overview':

                        this.overview = data

                        break

                    case 'courses':

                        this.courses = data.courses || []

                        break

                    case 'examiners':

                        this.examiners = data.examiners || []

                        this.mostActiveExaminer =

                            data.most_active_examiner || null

                        break

                    case 'students':

                        this.students = data.students || []

                        this.matchingStudents =

                            data.matching_students ?? this.students.length

                        break

                    case 'bookings':

                        this.bookingReport = data

                        break

                    case 'monthly':

                        this.monthlyReport = data

                        break

                }

            }

            catch (error) {

                if (

                    !this.componentActive ||

                    requestId !== this.requestId

                ) {

                    return

                }

                this.loadFailed = true

                if (!this.handleAuthError(error)) {

                    this.errorMessage =

                        error.response?.data?.message ||

                        'Unable to retrieve report data.'

                }

            }

            finally {

                if (requestId === this.requestId) {

                    this.loading = false

                }

            }

        },


        // ==================================================
        // Reset Student Search
        // ==================================================

        resetStudentSearch() {

            this.studentSearch = ''

            this.loadReport()

        },


        // ==================================================
        // Calculate Percentage
        // ==================================================

        percentage(value, total) {

            if (!total) {

                return 0

            }

            return Number(value || 0) / Number(total) * 100

        },


        // ==================================================
        // Progress Bar Width
        // ==================================================

        progressWidth(value) {

            const number = Number(value) || 0

            return `${Math.max(0, Math.min(number, 100))}%`

        },


        // ==================================================
        // Format Percentage
        // ==================================================

        formatPercentage(value) {

            if (value === null || value === undefined) {

                return '-'

            }

            const number = Number(value)

            if (!Number.isFinite(number)) {

                return '-'

            }

            return `${number.toFixed(2)}%`

        },


        // ==================================================
        // Format Total Marks
        // ==================================================

        formatMarks(performance) {

            if (!performance || !performance.published_results) {

                return '-'

            }

            return `${performance.total_marks_obtained}/${performance.total_max_marks}`

        },


        // ==================================================
        // Format Date
        // ==================================================

        formatDate(value) {

            if (!value) {

                return '-'

            }

            const date = new Date(`${value}T00:00:00Z`)

            if (Number.isNaN(date.getTime())) {

                return '-'

            }

            return new Intl.DateTimeFormat('en-IN', {

                day: '2-digit',

                month: 'short',

                year: 'numeric',

                timeZone: 'UTC'

            }).format(date)

        },


        // ==================================================
        // Status Badge
        // ==================================================

        statusClass(status) {

            const classes = {

                Active: 'bg-success',

                Inactive: 'bg-secondary',

                Available: 'bg-success',

                Full: 'bg-warning text-dark',

                Closed: 'bg-secondary',

                Completed: 'bg-success',

                Cancelled: 'bg-danger'

            }

            return classes[status] || 'bg-secondary'

        },


        // ==================================================
        // Authentication Error Handling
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

.summary-box {

    background-color: #f3f5f9;

    border: 1px solid #e5e7eb;

    border-radius: 8px;

    padding: 16px;

    height: 100%;

}

.report-bar {

    background-color: #365b87;

}

.legend-dot {

    display: inline-block;

    width: 12px;

    height: 12px;

    border-radius: 3px;

    flex-shrink: 0;

}

.donut-chart {

    width: 190px;

    height: 190px;

    border-radius: 50%;

    display: flex;

    align-items: center;

    justify-content: center;

}

.donut-center {

    width: 130px;

    height: 130px;

    background-color: white;

    border-radius: 50%;

    display: flex;

    flex-direction: column;

    align-items: center;

    justify-content: center;

}

.utilization-cell {

    min-width: 120px;

}

.monthly-chart-scroll {

    overflow-x: auto;

}

.monthly-chart {

    min-width: 600px;

    display: flex;

    gap: 12px;

    padding: 15px 8px 0;

}

.month-column {

    flex: 1;

    min-width: 35px;

    text-align: center;

}

.month-bars {

    height: 200px;

    display: flex;

    align-items: flex-end;

    justify-content: center;

    gap: 4px;

    border-bottom: 1px solid #d1d5db;

}

.month-bar {

    width: 17px;

    border-radius: 4px 4px 0 0;

    transition: height 0.3s ease;

}

.month-label {

    display: block;

    margin-top: 8px;

    color: #6b7280;

}

</style>
