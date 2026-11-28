import axios from 'axios'

// Create Axios instance
const api = axios.create({
    baseURL: 'http://127.0.0.1:5000/api',

    headers: {
        'Content-Type': 'application/json'
    },

    timeout: 10000
})

// Request interceptor
api.interceptors.request.use(
    (config) => {

        const token = sessionStorage.getItem('token')

        if (token) {
            config.headers.Authorization = `Bearer ${token}`
        }

        return config
    },

    (error) => {
        return Promise.reject(error)
    }
)

// Export API instance
export default api