
<template>

    <aside class="gradex-sidebar p-3">

        <!-- Sidebar Heading -->
        <h6 class="text-white-50 px-3 mt-2 mb-3">
            {{ role.toUpperCase() }} PANEL
        </h6>

        <!-- Navigation Links -->
        <nav class="nav flex-column">

            <router-link
                v-for="item in menuItems"
                :key="item.path"
                :to="item.path"
                class="nav-link"
            >
                {{ item.name }}
            </router-link>

        </nav>

    </aside>

</template>


<script>
export default {

    name: 'Sidebar',

    props: {

        role: {
            type: String,
            required: true
        }

    },

    computed: {

        menuItems() {

            // Admin Navigation
            if (this.role === 'Admin') {

                return [
                    {
                        name: 'Dashboard',
                        path: '/admin/dashboard'
                    },
                    {
                        name: 'Courses',
                        path: '/admin/courses'
                    },
                    {
                        name: 'Examinations',
                        path: '/admin/examinations'
                    },
                    {
                        name: 'Rubrics',
                        path: '/admin/rubrics'
                    },
                    {
                        name: 'Examiners',
                        path: '/admin/examiners'
                    },
                    {
                        name: 'Students',
                        path: '/admin/students'
                    },
                    {
                        name: 'Slots',
                        path: '/admin/slots'
                    },
                    {
                        name: 'Bookings',
                        path: '/admin/bookings'
                    },
                    {
                        name: 'Results',
                        path: '/admin/results'
                    },
                    {
                        name: 'Reports',
                        path: '/admin/reports'
                    }
                ]

            }

            // Examiner Navigation
            else if (this.role === 'Examiner') {

                return [
                    {
                        name: 'Dashboard',
                        path: '/examiner/dashboard'
                    },
                    {
                        name: 'Assigned Examinations',
                        path: '/examiner/examinations'
                    },
                    {
                        name: 'Manage Slots',
                        path: '/examiner/slots'
                    },
                    {
                        name: 'Booked Students',
                        path: '/examiner/students'
                    },
                    {
                        name: 'Evaluations',
                        path: '/examiner/evaluations'
                    },
                    {
                        name: 'Examination History',
                        path: '/examiner/history'
                    },
                    {
                        name: 'My Profile',
                        path: '/examiner/profile'
                    }
                ]

            }

            // Student Navigation
            else if (this.role === 'Student') {

                return [
                    {
                        name: 'Dashboard',
                        path: '/student/dashboard'
                    },
                    {
                        name: 'Available Examinations',
                        path: '/student/examinations'
                    },
                    {
                        name: 'My Bookings',
                        path: '/student/bookings'
                    },
                    {
                        name: 'My Results',
                        path: '/student/results'
                    },
                    {
                        name: 'Examination History',
                        path: '/student/history'
                    },
                    {
                        name: 'Notifications',
                        path: '/student/notifications'
                    },
                    {
                        name: 'My Profile',
                        path: '/student/profile'
                    }
                ]

            }

            return []

        }

    }

}
</script>
