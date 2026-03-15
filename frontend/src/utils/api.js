import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

export const getProfile     = ()          => api.get('/profile').then(r => r.data)
export const saveProfile    = (data)      => api.put('/profile', { data }).then(r => r.data)
export const uploadResume   = (file)      => {
  const fd = new FormData()
  fd.append('file', file)
  return api.post('/resume/upload', fd, { headers: { 'Content-Type': 'multipart/form-data' } }).then(r => r.data)
}
export const getApplications = ()         => api.get('/applications').then(r => r.data)
export const getStats        = ()         => api.get('/stats').then(r => r.data)
export const getBotStatus    = ()         => api.get('/bot/status').then(r => r.data)
export const startBot        = (platforms) => api.post('/bot/start', null, { params: { platforms } }).then(r => r.data)
export const stopBot         = ()         => api.post('/bot/stop').then(r => r.data)
export const getHealth       = ()         => api.get('/health').then(r => r.data)

export default api
