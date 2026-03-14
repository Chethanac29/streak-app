import { Trophy, Zap, Target } from 'lucide-react'

const DashboardStats = ({ stats }) => {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
      {/* Total Tasks */}
      <div className="bg-gradient-to-br from-blue-50 to-blue-100 dark:from-blue-900 dark:to-blue-800 rounded-lg p-6">
        <div className="flex items-start justify-between">
          <div>
            <p className="text-sm font-medium text-blue-600 dark:text-blue-300">Active Tasks</p>
            <p className="text-3xl font-bold text-blue-900 dark:text-blue-100 mt-2">{stats.totalTasks}</p>
          </div>
          <Target className="text-blue-500" size={32} />
        </div>
      </div>

      {/* Longest Streak */}
      <div className="bg-gradient-to-br from-orange-50 to-orange-100 dark:from-orange-900 dark:to-orange-800 rounded-lg p-6">
        <div className="flex items-start justify-between">
          <div>
            <p className="text-sm font-medium text-orange-600 dark:text-orange-300">Longest Streak</p>
            <p className="text-3xl font-bold text-orange-900 dark:text-orange-100 mt-2">{stats.longestStreak} days</p>
          </div>
          <Zap className="text-orange-500" size={32} />
        </div>
      </div>

      {/* Total Completions */}
      <div className="bg-gradient-to-br from-green-50 to-green-100 dark:from-green-900 dark:to-green-800 rounded-lg p-6">
        <div className="flex items-start justify-between">
          <div>
            <p className="text-sm font-medium text-green-600 dark:text-green-300">Total Completions</p>
            <p className="text-3xl font-bold text-green-900 dark:text-green-100 mt-2">{stats.totalCompletions}</p>
          </div>
          <Trophy className="text-green-500" size={32} />
        </div>
      </div>
    </div>
  )
}

export default DashboardStats
