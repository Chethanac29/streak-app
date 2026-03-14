import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import Navbar from '../components/Navbar'
import TaskCard from '../components/TaskCard'
import TaskForm from '../components/TaskForm'
import DashboardStats from '../components/DashboardStats'
import BadgeDisplay from '../components/BadgeDisplay'
import Notepad from './Notepad'
import useAuthStore from '../store/authStore'
import useTaskStore from '../store/taskStore'
import { tasksAPI } from '../services/api'

const Dashboard = () => {
  const navigate = useNavigate()
  const { user } = useAuthStore()
  const { tasks, setTasks, updateTask } = useTaskStore()

  const [isDarkMode, setIsDarkMode] = useState(false)
  const [isFormOpen, setIsFormOpen] = useState(false)
  const [isLoading, setIsLoading] = useState(false)
  const [badges, setBadges] = useState([])
  const [activeTab, setActiveTab] = useState('streak') // streak or notepad

  useEffect(() => {
    // Check dark mode preference
    if (localStorage.getItem('darkMode') === 'true') {
      setIsDarkMode(true)
      document.documentElement.classList.add('dark')
    }
  }, [])

  useEffect(() => {
    if (!user) {
      navigate('/login')
      return
    }
    fetchTasks()
  }, [user, navigate])

  const fetchTasks = async () => {
    try {
      setIsLoading(true)
      const response = await tasksAPI.getTasks()
      setTasks(response.data)
      // Calculate badges from tasks (you'd need backend support for this)
      setBadges([])
    } catch (error) {
      console.error('Error fetching tasks:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const handleAddTask = async (formData) => {
    try {
      setIsLoading(true)
      const response = await tasksAPI.createTask(formData)
      setTasks([response.data, ...tasks])
      setIsFormOpen(false)
    } catch (error) {
      console.error('Error creating task:', error)
    } finally {
      setIsLoading(false)
    }
  }

  const handleCompleteTask = async (taskId) => {
    try {
      const response = await tasksAPI.completeTask(taskId)
      updateTask(taskId, { completed_today: true, current_streak: response.data.current_streak })
    } catch (error) {
      if (error.response?.status !== 409) {
        console.error('Error completing task:', error)
      }
    }
  }

  const handleUncompleteTask = async (taskId) => {
    try {
      const response = await tasksAPI.uncompleteTask(taskId)
      updateTask(taskId, { completed_today: false, current_streak: response.data.current_streak })
    } catch (error) {
      console.error('Error uncompleting task:', error)
    }
  }

  const handleToggleDarkMode = () => {
    const newDarkMode = !isDarkMode
    setIsDarkMode(newDarkMode)
    localStorage.setItem('darkMode', newDarkMode)
    if (newDarkMode) {
      document.documentElement.classList.add('dark')
    } else {
      document.documentElement.classList.remove('dark')
    }
  }

  // Calculate stats
  const stats = {
    totalTasks: tasks.length,
    longestStreak: Math.max(...tasks.map((t) => t.longest_streak || 0), 0),
    totalCompletions: tasks.reduce((sum, t) => sum + (t.total_completions || 0), 0),
  }

  return (
    <div className={isDarkMode ? 'dark' : ''}>
      <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
        <Navbar
          onAddTask={() => setIsFormOpen(true)}
          isDarkMode={isDarkMode}
          onToggleDarkMode={handleToggleDarkMode}
        />

        {/* Tab Navigation */}
        <div className="border-b border-gray-200 dark:border-gray-700 sticky top-0 z-10 bg-gray-50 dark:bg-gray-900">
          <div className="max-w-6xl mx-auto px-4 flex items-center gap-0">
            <button
              onClick={() => setActiveTab('streak')}
              className={`px-6 py-4 font-semibold text-lg border-b-4 transition ${
                activeTab === 'streak'
                  ? 'border-blue-500 text-blue-600 dark:text-blue-400'
                  : 'border-transparent text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-gray-200'
              }`}
            >
              🔥 Streak Tracker
            </button>
            <button
              onClick={() => setActiveTab('notepad')}
              className={`px-6 py-4 font-semibold text-lg border-b-4 transition ${
                activeTab === 'notepad'
                  ? 'border-blue-500 text-blue-600 dark:text-blue-400'
                  : 'border-transparent text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-gray-200'
              }`}
            >
              📝 Notepad
            </button>
          </div>
        </div>

        {/* Content */}
        {activeTab === 'streak' ? (
          <main className="max-w-6xl mx-auto px-4 py-8">
            {/* Stats */}
            <DashboardStats stats={stats} />

            {/* Tasks */}
            <section className="mb-12">
              <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-6">Your Tasks</h2>
              {isLoading && tasks.length === 0 ? (
                <p className="text-gray-500 dark:text-gray-400">Loading tasks...</p>
              ) : tasks.length === 0 ? (
                <div className="text-center py-12 bg-white dark:bg-gray-800 rounded-lg">
                  <p className="text-gray-500 dark:text-gray-400 mb-4">No tasks yet. Create one to get started!</p>
                  <button
                    onClick={() => setIsFormOpen(true)}
                    className="inline-flex items-center gap-2 bg-blue-500 hover:bg-blue-600 text-white px-6 py-2 rounded-lg font-medium transition-colors"
                  >
                    Create Task
                  </button>
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                  {tasks.map((task) => (
                    <TaskCard
                      key={task.id}
                      task={task}
                      onComplete={handleCompleteTask}
                      onUncomplete={handleUncompleteTask}
                    />
                  ))}
                </div>
              )}
            </section>

            {/* Badges */}
            <section>
              <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-6">Achievements</h2>
              <div className="bg-white dark:bg-gray-800 rounded-lg p-8">
                <BadgeDisplay badges={badges} />
              </div>
            </section>
          </main>
        ) : (
          <Notepad />
        )}

        {/* Task Form Modal */}
        <TaskForm
          isOpen={isFormOpen}
          onClose={() => setIsFormOpen(false)}
          onSubmit={handleAddTask}
          isLoading={isLoading}
        />
      </div>
    </div>
  )
}

export default Dashboard
