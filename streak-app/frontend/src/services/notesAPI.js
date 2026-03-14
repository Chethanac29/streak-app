import api from './api'

const notesAPI = {
  // Get all notes with optional filter
  getNotes: async (filter = 'all') => {
    const response = await api.get(`/notes?filter=${filter}`)
    return response.data
  },

  // Create new note
  createNote: async (noteData) => {
    const response = await api.post('/notes', noteData)
    return response.data
  },

  // Update note (toggle completion, edit, etc)
  updateNote: async (noteId, noteData) => {
    const response = await api.put(`/notes/${noteId}`, noteData)
    return response.data
  },

  // Delete note
  deleteNote: async (noteId) => {
    const response = await api.delete(`/notes/${noteId}`)
    return response.data
  },

  // Get statistics
  getStatistics: async () => {
    const response = await api.get('/notes/statistics')
    return response.data
  },

  // Toggle note completion
  toggleCompletion: async (noteId, isCompleted) => {
    const response = await api.put(`/notes/${noteId}`, { is_completed: isCompleted })
    return response.data
  },
}

export default notesAPI
