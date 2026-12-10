import { createApp } from 'vue'
import App from './App.vue'

// Import Vue Router
import router from './router/index.js'

// Create Vue application
const app = createApp(App)

// Register Vue Router
app.use(router)

// Mount Vue application
app.mount('#app')