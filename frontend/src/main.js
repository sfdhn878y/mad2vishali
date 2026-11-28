import { createApp } from 'vue'
import App from './App.vue'

// Import Vue Router
import router from './router/index.js'

// Import Bootstrap CSS
import 'bootstrap/dist/css/bootstrap.min.css'

// Import Bootstrap JavaScript
import 'bootstrap/dist/js/bootstrap.bundle.min.js'

// Import GradeX custom CSS
import './assets/style.css'

// Create Vue application
const app = createApp(App)

// Register Vue Router
app.use(router)

// Mount Vue application
app.mount('#app')