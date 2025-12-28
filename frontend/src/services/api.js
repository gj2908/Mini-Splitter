import { api } from 'src/boot/axios'

// Users API
export const usersApi = {
  getAll: () => api.get('/api/users'),
  getById: (id) => api.get(`/api/users/${id}`),
  create: (user) => api.post('/api/users', user),
  update: (id, user) => api.put(`/api/users/${id}`, user),
  delete: (id) => api.delete(`/api/users/${id}`)
}

// Groups API
export const groupsApi = {
  getAll: () => api.get('/api/groups'),
  getById: (id) => api.get(`/api/groups/${id}`),
  create: (group) => api.post('/api/groups', group),
  update: (id, group) => api.put(`/api/groups/${id}`, group),
  delete: (id) => api.delete(`/api/groups/${id}`),
  addMember: (groupId, userId) => api.post(`/api/groups/${groupId}/members/${userId}`),
  removeMember: (groupId, userId) => api.delete(`/api/groups/${groupId}/members/${userId}`)
}

// Expenses API
export const expensesApi = {
  getAll: (groupId = null) => {
    const params = groupId ? { group_id: groupId } : {}
    return api.get('/api/expenses', { params })
  },
  getById: (id) => api.get(`/api/expenses/${id}`),
  create: (expense) => api.post('/api/expenses', expense),
  update: (id, expense) => api.put(`/api/expenses/${id}`, expense),
  delete: (id) => api.delete(`/api/expenses/${id}`)
}

// Debts API
export const debtsApi = {
  getGroupDebts: (groupId) => api.get(`/api/debts/group/${groupId}`),
  getUserDebts: (userId) => api.get(`/api/debts/user/${userId}`),
  getGroupDebtsDetailed: (groupId) => api.get(`/api/debts/group/${groupId}/detailed`)
}

