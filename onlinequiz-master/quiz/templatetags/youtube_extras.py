from django import template
import re

register = template.Library()

@register.filter
def youtube_id(url):
    """
    Extract the YouTube video ID from a full URL.
    Supports various YouTube URL formats.
    """
    regex = (
        r'(?:https?:\/\/)?(?:www\.)?(?:youtube\.com\/(?:watch\?v=|embed\/)|youtu\.be\/)([^\s&]+)'
    )
    match = re.search(regex, url)
    return match.group(1) if match else url
