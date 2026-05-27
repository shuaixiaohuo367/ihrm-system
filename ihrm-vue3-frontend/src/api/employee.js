import apiClient from './request'

export default {
  getList(params) {
    return apiClient.get('/employees', { params })
  },
  get(id) {
    return apiClient.get(`/employees/${id}`)
  },
  create(data) {
    return apiClient.post('/employees', data)
  },
  update(id, data) {
    return apiClient.put(`/employees/${id}`, data)
  },
  delete(id) {
    return apiClient.delete(`/employees/${id}`)
  },
  changeStatus(id, status) {
    return apiClient.patch(`/employees/${id}/status`, { status })
  },
  search(keyword, params = {}) {
    return apiClient.get('/employees/search', { params: { keyword, ...params } })
  }
}
