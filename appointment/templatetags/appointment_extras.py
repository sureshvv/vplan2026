from django import template

register = template.Library()


@register.filter
def chunk(value, chunk_size):
    """Split a list into chunks of given size."""
    if not value:
        return []
    
    # Convert to list if it's a queryset
    value = list(value)
    
    chunks = []
    for i in range(0, len(value), chunk_size):
        chunks.append(value[i:i + chunk_size])
    return chunks


@register.filter
def get_item(dictionary, key):
    """Get an item from a dictionary."""
    return dictionary.get(key)
