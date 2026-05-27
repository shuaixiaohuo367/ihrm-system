import apiClient from './request'

export default {
  getTemplateList(params) {
    return apiClient.get('/performance/templates', { params })
  },
  getTemplate(id) {
    return apiClient.get(`/performance/templates/${id}`)
  },
  createTemplate(data) {
    return apiClient.post('/performance/templates', data)
  },
  updateTemplate(id, data) {
    return apiClient.put(`/performance/templates/${id}`, data)
  },
  deleteTemplate(id) {
    return apiClient.delete(`/performance/templates/${id}`)
  },
  getReviewList(params) {
    return apiClient.get('/performance/reviews', { params })
  },
  submitReview(data) {
    return apiClient.post('/performance/reviews', data)
  },
  updateReview(id, data) {
    return apiClient.put(`/performance/reviews/${id}`, data)
  },
  deleteReview(id) {
    return apiClient.delete(`/performance/reviews/${id}`)
  },
  approveReview(id, data) {
    return apiClient.post(`/performance/reviews/${id}/approve`, data)
  },
  getStatistics(params) {
    return apiClient.get('/performance/statistics', { params })
  }
}
