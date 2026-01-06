"""
Factory Pattern implementation for creating different media types.
"""

from models import Movie, WebShow, Song


class MediaFactory:
    """Factory class for creating media objects based on type."""
    
    @staticmethod
    def create_media(media_type, title):
        """
        Create a media object based on the type.
        
        Args:
            media_type (str): Type of media ('movie', 'webshow', 'song')
            title (str): Title of the media
            
        Returns:
            Media: Appropriate media object
            
        Raises:
            ValueError: If media_type is invalid
        """
        media_type = media_type.lower()
        
        if media_type == "movie":
            return Movie(title)
        elif media_type == "webshow":
            return WebShow(title)
        elif media_type == "song":
            return Song(title)
        else:
            raise ValueError(f"Invalid media type: {media_type}. Must be 'movie', 'webshow', or 'song'")
