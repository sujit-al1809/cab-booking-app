import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('cab_token')
  if (token) {
    config.headers.Authentication-Token = token
  }
  return config
})

export default api
