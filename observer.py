"""
Observer Pattern implementation for real-time notifications.
"""


class Observer:
    """Abstract observer interface."""
    
    def update(self, message):
        """Update method to be implemented by concrete observers."""
        raise NotImplementedError("Subclass must implement update method")


class UserObserver(Observer):
    """Concrete observer for user notifications."""
    
    def __init__(self, name):
        self.name = name
    
    def update(self, message):
        """Notify the user with a message."""
        print(f"[Notification to {self.name}] {message}")


class ReviewSubject:
    """Subject class that notifies observers about review events."""
    
    def __init__(self):
        self.observers = []
    
    def subscribe(self, observer):
        """Subscribe an observer to receive notifications."""
        if observer not in self.observers:
            self.observers.append(observer)
    
    def unsubscribe(self, observer):
        """Unsubscribe an observer from notifications."""
        if observer in self.observers:
            self.observers.remove(observer)
    
    def notify(self, message):
        """Notify all subscribed observers."""
        for observer in self.observers:
            observer.update(message)
