import { create } from 'zustand'

const useTaskStore = create((set, get) => ({
  tasks: [],
  selectedTask: null,
  isLoading: false,
  error: null,

  setTasks: (tasks) => set({ tasks }),
  setSelectedTask: (task) => set({ selectedTask: task }),
  setIsLoading: (isLoading) => set({ isLoading }),
  setError: (error) => set({ error }),

  addTask: (task) => {
    set((state) => ({
      tasks: [task, ...state.tasks]
    }))
  },

  updateTask: (taskId, updatedTask) => {
    set((state) => ({
      tasks: state.tasks.map((task) =>
        task.id === taskId ? { ...task, ...updatedTask } : task
      ),
      selectedTask: state.selectedTask?.id === taskId ? { ...state.selectedTask, ...updatedTask } : state.selectedTask,
    }))
  },

  removeTask: (taskId) => {
    set((state) => ({
      tasks: state.tasks.filter((task) => task.id !== taskId),
      selectedTask: state.selectedTask?.id === taskId ? null : state.selectedTask,
    }))
  },

  completeTask: (taskId) => {
    set((state) => ({
      tasks: state.tasks.map((task) =>
        task.id === taskId ? { ...task, completed_today: true, current_streak: task.current_streak + 1 } : task
      ),
    }))
  },
}))

export default useTaskStore
