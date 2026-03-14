import { CheckCircle, Circle, Undo2 } from 'lucide-react'

const TaskCard = ({ task, onComplete, onUncomplete }) => {
  const handleComplete = async () => {
    try {
      await onComplete(task.id)
    } catch (error) {
      console.error('Error completing task:', error)
    }
  }

  const handleUncomplete = async () => {
    try {
      await onUncomplete(task.id)
    } catch (error) {
      console.error('Error uncompleting task:', error)
    }
  }

  return (
    <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm hover:shadow-md transition-shadow p-4 flex flex-col gap-3">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <h3 className="text-lg font-semibold text-gray-900 dark:text-white">{task.name}</h3>
          {task.description && (
            <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">{task.description}</p>
          )}
        </div>
        <span
          className="px-2.5 py-1 rounded-full text-xs font-medium bg-opacity-10"
          style={{
            backgroundColor: task.color + '20',
            color: task.color,
          }}
        >
          {task.category}
        </span>
      </div>

      {/* Streaks */}
      <div className="grid grid-cols-3 gap-2 py-2 border-y border-gray-200 dark:border-gray-700">
        <div className="text-center">
          <div className="text-2xl font-bold text-red-500">{task.current_streak}</div>
          <div className="text-xs text-gray-600 dark:text-gray-400">Current</div>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-orange-500">{task.longest_streak}</div>
          <div className="text-xs text-gray-600 dark:text-gray-400">Best</div>
        </div>
        <div className="text-center">
          <div className="text-2xl font-bold text-blue-500">{task.total_completions}</div>
          <div className="text-xs text-gray-600 dark:text-gray-400">Total</div>
        </div>
      </div>

      {/* Action Button */}
      {task.completed_today ? (
        <div className="flex gap-2">
          <button
            disabled
            className="flex-1 flex items-center justify-center gap-2 py-2.5 rounded-lg font-medium bg-green-50 dark:bg-green-900 text-green-700 dark:text-green-300 cursor-default"
          >
            <CheckCircle size={18} />
            Completed Today
          </button>
          <button
            onClick={handleUncomplete}
            className="flex-none px-3 py-2.5 rounded-lg font-medium bg-gray-200 hover:bg-gray-300 dark:bg-gray-700 dark:hover:bg-gray-600 text-gray-700 dark:text-gray-300 transition-all"
            title="Undo completion"
          >
            <Undo2 size={18} />
          </button>
        </div>
      ) : (
        <button
          onClick={handleComplete}
          className="w-full flex items-center justify-center gap-2 py-2.5 rounded-lg font-medium transition-all bg-blue-500 hover:bg-blue-600 text-white shadow-sm hover:shadow"
        >
          <Circle size={18} />
          Mark Complete
        </button>
      )}
    </div>
  )
}

export default TaskCard
