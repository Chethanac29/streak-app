import React, { useState, useEffect } from 'react'
import notesAPI from '../services/notesAPI'
import { Trash2, Plus, CheckCircle2, Circle, AlertCircle, Zap } from 'lucide-react'

export default function Notepad() {
  const [notes, setNotes] = useState([])
  const [filter, setFilter] = useState('all') // all, active, completed
  const [newNoteTitle, setNewNoteTitle] = useState('')
  const [newNoteDescription, setNewNoteDescription] = useState('')
  const [newNotePriority, setNewNotePriority] = useState('medium')
  const [newNoteDeadline, setNewNoteDeadline] = useState('')
  const [loading, setLoading] = useState(false)
  const [stats, setStats] = useState({ total: 0, completed: 0, pending: 0, overdue: 0 })
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  // Fetch notes and stats on mount and when filter changes
  useEffect(() => {
    fetchNotes()
    fetchStatistics()
  }, [])

  const fetchNotes = async () => {
    try {
      setError('')
      const data = await notesAPI.getNotes(filter)
      setNotes(data.notes)
    } catch (err) {
      setError('Failed to fetch notes')
      console.error(err)
    }
  }

  const fetchNotesWithFilter = async (filterType) => {
    try {
      setError('')
      const data = await notesAPI.getNotes(filterType)
      setNotes(data.notes)
    } catch (err) {
      setError('Failed to fetch notes')
      console.error(err)
    }
  }

  const fetchStatistics = async () => {
    try {
      const data = await notesAPI.getStatistics()
      setStats(data)
    } catch (err) {
      console.error('Failed to fetch statistics:', err)
    }
  }

  const handleAddNote = async (e) => {
    e.preventDefault()
    
    if (!newNoteTitle.trim()) {
      setError('Note title is required')
      return
    }

    try {
      setLoading(true)
      setError('')
      setSuccess('')

      await notesAPI.createNote({
        title: newNoteTitle,
        description: newNoteDescription,
        priority: newNotePriority,
        deadline: newNoteDeadline || null
      })

      setSuccess('Note added successfully!')
      setNewNoteTitle('')
      setNewNoteDescription('')
      setNewNotePriority('medium')
      setNewNoteDeadline('')

      // Refetch notes
      await fetchNotes()
      await fetchStatistics()

      // Clear success message after 2 seconds
      setTimeout(() => setSuccess(''), 2000)
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to add note')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const handleToggleCompletion = async (noteId, currentStatus) => {
    try {
      setError('')
      await notesAPI.toggleCompletion(noteId, !currentStatus)
      
      // Update local state
      const updatedNotes = notes.map(note =>
        note.id === noteId ? { ...note, is_completed: !currentStatus } : note
      )
      setNotes(updatedNotes)
      await fetchStatistics()
    } catch (err) {
      setError('Failed to update note')
      console.error(err)
    }
  }

  const handleDeleteNote = async (noteId) => {
    if (window.confirm('Are you sure you want to delete this note?')) {
      try {
        setError('')
        await notesAPI.deleteNote(noteId)
        
        // Update local state
        setNotes(notes.filter(note => note.id !== noteId))
        await fetchStatistics()
      } catch (err) {
        setError('Failed to delete note')
        console.error(err)
      }
    }
  }

  const handleFilterChange = (newFilter) => {
    setFilter(newFilter)
    fetchNotesWithFilter(newFilter)
  }

  const getDeadlineStatus = (deadline) => {
    if (!deadline) return null
    
    const deadlineDate = new Date(deadline)
    const now = new Date()
    const diffMs = deadlineDate - now
    const diffDays = diffMs / (1000 * 60 * 60 * 24)
    
    if (diffDays < 0) return { status: 'overdue', text: 'Overdue', color: 'text-red-600' }
    if (diffDays < 1) return { status: 'urgent', text: 'Today', color: 'text-orange-600' }
    if (diffDays < 7) return { status: 'soon', text: `${Math.ceil(diffDays)}d left`, color: 'text-yellow-600' }
    return { status: 'normal', text: deadlineDate.toLocaleDateString(), color: 'text-gray-500' }
  }

  const getPriorityColor = (priority) => {
    const colors = {
      high: 'bg-red-100 border-l-4 border-red-500',
      medium: 'bg-blue-100 border-l-4 border-blue-500',
      low: 'bg-green-100 border-l-4 border-green-500'
    }
    return colors[priority] || colors.medium
  }

  const getPriorityBadge = (priority) => {
    const badges = {
      high: <span className="text-xs font-bold text-red-700 bg-red-200 px-2 py-1 rounded">High</span>,
      medium: <span className="text-xs font-bold text-blue-700 bg-blue-200 px-2 py-1 rounded">Med</span>,
      low: <span className="text-xs font-bold text-green-700 bg-green-200 px-2 py-1 rounded">Low</span>
    }
    return badges[priority] || badges.medium
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 p-6">
      <div className="max-w-3xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-gray-800 mb-2 flex items-center gap-2">
            📝 Daily Notepad
          </h1>
          <p className="text-gray-600">Keep track of your daily tasks and notes with deadlines</p>
        </div>

        {/* Statistics */}
        <div className="grid grid-cols-4 gap-4 mb-8">
          <div className="bg-white rounded-lg shadow p-4">
            <p className="text-gray-500 text-sm">Total Notes</p>
            <p className="text-2xl font-bold text-blue-600">{stats.total}</p>
          </div>
          <div className="bg-white rounded-lg shadow p-4">
            <p className="text-gray-500 text-sm">Completed</p>
            <p className="text-2xl font-bold text-green-600">{stats.completed}</p>
          </div>
          <div className="bg-white rounded-lg shadow p-4">
            <p className="text-gray-500 text-sm">Pending</p>
            <p className="text-2xl font-bold text-orange-600">{stats.pending}</p>
          </div>
          <div className="bg-white rounded-lg shadow p-4">
            <p className="text-gray-500 text-sm">Overdue</p>
            <p className="text-2xl font-bold text-red-600">{stats.overdue}</p>
          </div>
        </div>

        {/* Add Note Form */}
        <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
          <h2 className="text-lg font-semibold text-gray-800 mb-4 flex items-center gap-2">
            <Plus size={20} className="text-blue-600" />
            Add New Note
          </h2>
          
          <form onSubmit={handleAddNote} className="space-y-4">
            <input
              type="text"
              placeholder="Note title..."
              value={newNoteTitle}
              onChange={(e) => setNewNoteTitle(e.target.value)}
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              disabled={loading}
            />
            
            <textarea
              placeholder="Description (optional)..."
              value={newNoteDescription}
              onChange={(e) => setNewNoteDescription(e.target.value)}
              rows="2"
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              disabled={loading}
            />

            <div className="grid grid-cols-3 gap-4">
              <div>
                <label className="block text-sm text-gray-600 mb-2">Priority</label>
                <select
                  value={newNotePriority}
                  onChange={(e) => setNewNotePriority(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  disabled={loading}
                >
                  <option value="low">Low</option>
                  <option value="medium">Medium</option>
                  <option value="high">High</option>
                </select>
              </div>

              <div>
                <label className="block text-sm text-gray-600 mb-2">Deadline</label>
                <input
                  type="datetime-local"
                  value={newNoteDeadline}
                  onChange={(e) => setNewNoteDeadline(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  disabled={loading}
                />
              </div>

              <div className="flex items-end">
                <button
                  type="submit"
                  disabled={loading}
                  className="w-full bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 disabled:bg-gray-400 transition"
                >
                  {loading ? 'Adding...' : 'Add Note'}
                </button>
              </div>
            </div>
          </form>

          {error && (
            <div className="mt-4 p-3 bg-red-100 text-red-700 rounded-lg text-sm">
              ⚠️ {error}
            </div>
          )}

          {success && (
            <div className="mt-4 p-3 bg-green-100 text-green-700 rounded-lg text-sm">
              ✓ {success}
            </div>
          )}
        </div>

        {/* Filter Tabs */}
        <div className="flex gap-2 mb-8 bg-white rounded-lg shadow p-2">
          <button
            onClick={() => handleFilterChange('all')}
            className={`px-4 py-2 rounded-lg font-medium transition ${
              filter === 'all'
                ? 'bg-blue-600 text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            All ({stats.total})
          </button>
          <button
            onClick={() => handleFilterChange('active')}
            className={`px-4 py-2 rounded-lg font-medium transition ${
              filter === 'active'
                ? 'bg-blue-600 text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            Active ({stats.pending})
          </button>
          <button
            onClick={() => handleFilterChange('completed')}
            className={`px-4 py-2 rounded-lg font-medium transition ${
              filter === 'completed'
                ? 'bg-blue-600 text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            Completed ({stats.completed})
          </button>
        </div>

        {/* Notes List */}
        <div className="space-y-3">
          {notes.length === 0 ? (
            <div className="bg-white rounded-lg shadow p-12 text-center">
              <p className="text-gray-500 text-lg">No notes yet. Create one to get started! 🎯</p>
            </div>
          ) : (
            notes.map((note) => {
              const deadlineInfo = getDeadlineStatus(note.deadline)
              return (
                <div
                  key={note.id}
                  className={`bg-white rounded-lg shadow p-4 transition hover:shadow-lg ${getPriorityColor(note.priority)}`}
                >
                  <div className="flex items-start gap-3">
                    {/* Completion Toggle */}
                    <button
                      onClick={() => handleToggleCompletion(note.id, note.is_completed)}
                      className="mt-1 text-gray-400 hover:text-blue-600 transition"
                      title={note.is_completed ? 'Mark as incomplete' : 'Mark as complete'}
                    >
                      {note.is_completed ? (
                        <CheckCircle2 size={24} className="text-green-600" />
                      ) : (
                        <Circle size={24} />
                      )}
                    </button>

                    {/* Note Content */}
                    <div className="flex-1">
                      <div className="flex items-start justify-between gap-2">
                        <div className="flex-1">
                          <h3
                            className={`text-lg font-semibold transition ${
                              note.is_completed
                                ? 'line-through text-gray-500'
                                : 'text-gray-800'
                            }`}
                          >
                            {note.title}
                          </h3>
                          {note.description && (
                            <p
                              className={`text-sm mt-1 transition ${
                                note.is_completed
                                  ? 'line-through text-gray-400'
                                  : 'text-gray-600'
                              }`}
                            >
                              {note.description}
                            </p>
                          )}
                        </div>

                        {/* Delete Button */}
                        <button
                          onClick={() => handleDeleteNote(note.id)}
                          className="text-gray-400 hover:text-red-600 transition mt-1"
                          title="Delete note"
                        >
                          <Trash2 size={20} />
                        </button>
                      </div>

                      {/* Meta Info */}
                      <div className="flex items-center gap-3 mt-3 flex-wrap">
                        {getPriorityBadge(note.priority)}

                        {note.is_overdue && (
                          <span className="flex items-center gap-1 text-xs font-semibold text-red-700 bg-red-200 px-2 py-1 rounded">
                            <AlertCircle size={14} />
                            Overdue
                          </span>
                        )}

                        {note.deadline && (
                          <span className={`text-xs font-medium ${deadlineInfo?.color}`}>
                            📅 {deadlineInfo?.text}
                          </span>
                        )}

                        <span className="text-xs text-gray-400">
                          Created: {new Date(note.created_at).toLocaleDateString()}
                        </span>

                        {note.is_completed && note.completed_at && (
                          <span className="text-xs text-green-600 font-medium">
                            ✓ Completed: {new Date(note.completed_at).toLocaleDateString()}
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              )
            })
          )}
        </div>
      </div>
    </div>
  )
}
