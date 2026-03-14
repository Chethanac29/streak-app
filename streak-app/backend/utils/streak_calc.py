from datetime import datetime, date, timedelta

def calculate_current_streak(completions):
    """
    Calculate current streak from completion dates.
    Streak breaks if a day is skipped.
    
    Args:
        completions: List of Completion objects sorted by date (newest first)
    
    Returns:
        int: Current streak count (consecutive days)
    """
    if not completions:
        return 0
    
    # Sort by completed_date descending (newest first)
    sorted_completions = sorted(completions, key=lambda c: c.completed_date, reverse=True)
    
    # Today's date
    today = date.today()
    current_streak = 0
    expected_date = today
    
    for completion in sorted_completions:
        # If completion is today or yesterday, continue the streak
        if completion.completed_date == expected_date or completion.completed_date == expected_date - timedelta(days=1):
            current_streak += 1
            expected_date = completion.completed_date - timedelta(days=1)
        else:
            # Streak broken
            break
    
    return current_streak

def calculate_longest_streak(completions):
    """
    Calculate longest streak from all completion history.
    
    Args:
        completions: List of Completion objects
    
    Returns:
        int: Longest streak count
    """
    if not completions:
        return 0
    
    # Sort by completed_date ascending (oldest first)
    sorted_completions = sorted(completions, key=lambda c: c.completed_date)
    
    longest_streak = 1
    current_streak = 1
    
    for i in range(1, len(sorted_completions)):
        prev_date = sorted_completions[i - 1].completed_date
        curr_date = sorted_completions[i].completed_date
        
        # Check if consecutive days
        if (curr_date - prev_date).days == 1:
            current_streak += 1
            longest_streak = max(longest_streak, current_streak)
        else:
            current_streak = 1
    
    return longest_streak

def is_task_completed_today(completions):
    """
    Check if task has been completed today.
    
    Args:
        completions: List of Completion objects
    
    Returns:
        bool: True if completed today, False otherwise
    """
    today = date.today()
    for completion in completions:
        if completion.completed_date == today:
            return True
    return False
