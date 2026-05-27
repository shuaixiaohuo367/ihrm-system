import apiClient from './request'

export default {
  login(username, password) {
    return apiClient.post('/login', { username, password })
  },
  logout() {
    return apiClient.post('/logout')
  },
  getCurrentUser() {
    return apiClient.get('/user/current')
  },
  refreshToken() {
    return apiClient.post('/token/refresh')
  }
}
