
<template>

    <nav class="navbar gradex-navbar px-4 py-3">

        <!-- Project Name -->
        <span class="gradex-brand">
            GradeX
        </span>

        <!-- User Role and Logout -->
        <div class="d-flex align-items-center gap-3">

            <span>{{ role }}</span>

            <button
                class="btn btn-outline-light btn-sm"
                @click="logout"
            >
                Logout
            </button>

        </div>

    </nav>

</template>


<script>
export default {

    name: 'Navbar',

    props: {

        role: {
            type: String,
            required: true
        }

    },

    methods: {

        logout() {

            sessionStorage.removeItem('token')
            sessionStorage.removeItem('role')

            this.$router.push('/')

        }

    }

}
</script>
