"""
Media models for the review system.
"""


class Media:
    """Base class for all media types."""
    
    def __init__(self, title):
        self.title = title
    
    def __repr__(self):
        return f"{self.__class__.__name__}(title='{self.title}')"


class Movie(Media):
    """Movie media type."""
    type = "movie"


class WebShow(Media):
    """Web show media type."""
    type = "webshow"


class Song(Media):
    """Song media type."""
    type = "song"
