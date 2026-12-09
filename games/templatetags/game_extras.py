from django import template
import re

register = template.Library()


@register.filter
def youtube_embed_url(url):
    if not url:
        return ''
    
    # Если уже embed формат
    if 'youtube.com/embed/' in url:
        return url
    
    # Извлечение video ID из разных форматов YouTube URL
    # Паттерн для youtube.com/watch?v=VIDEO_ID
    match = re.search(r'[?&]v=([a-zA-Z0-9_-]{11})', url)
    if match:
        video_id = match.group(1)
        return f'https://www.youtube.com/embed/{video_id}'
    
    # Паттерн для youtu.be/VIDEO_ID
    match = re.search(r'youtu\.be/([a-zA-Z0-9_-]{11})', url)
    if match:
        video_id = match.group(1)
        return f'https://www.youtube.com/embed/{video_id}'
    
    # Если ничего не найдено, возвращаем исходный URL
    return url

