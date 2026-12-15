def is_expired(current, expiry):
    """Equal times are expired. Python int does not wrap like Kotlin Long."""
    return current >= expiry
