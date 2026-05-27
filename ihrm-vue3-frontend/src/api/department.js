import apiClient from './request'

export default {
  getList(params) {
    return apiClient.get('/departments', { params })
  },
  getTree() {
    return apiClient.get('/departments/tree')
  },
  get(id) {
    return apiClient.get(`/departments/${id}`)
  },
  create(data) {
    return apiClient.post('/departments', data)
  },
  update(id, data) {
    return apiClient.put(`/departments/${id}`, data)
  },
  delete(id) {
    return apiClient.delete(`/departments/${id}`)
  },
  getEmployees(id, params = {}) {
    return apiClient.get(`/departments/${id}/employees`, { params })
  }
}
