import apiClient from './apiClient'
export const sendMessage      = (body) => apiClient.post('/chat/send/', body).then(r => r.data)
export const getConversations = ()     => apiClient.get('/chat/conversations/').then(r => r.data)
