const Badge = ({ badge }) => {
  return (
    <div className="flex flex-col items-center gap-2 p-3 bg-gray-50 dark:bg-gray-800 rounded-lg hover:shadow-md transition-shadow">
      <div className="text-2xl">{badge.icon}</div>
      <h4 className="text-sm font-semibold text-gray-900 dark:text-white text-center">{badge.name}</h4>
      <p className="text-xs text-gray-600 dark:text-gray-400 text-center line-clamp-2">{badge.description}</p>
    </div>
  )
}

const BadgeDisplay = ({ badges }) => {
  if (!badges || badges.length === 0) {
    return (
      <div className="text-center py-8 text-gray-500 dark:text-gray-400">
        <p>No badges earned yet. Keep up the streaks! 🚀</p>
      </div>
    )
  }

  return (
    <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-3">
      {badges.map((badge) => (
        <Badge key={badge.id} badge={badge} />
      ))}
    </div>
  )
}

export default BadgeDisplay
