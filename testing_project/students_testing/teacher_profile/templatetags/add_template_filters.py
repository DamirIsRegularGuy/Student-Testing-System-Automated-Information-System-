from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """Gets an item from a dictionary using the key."""
    if dictionary is None:
        return None
    return dictionary.get(str(key)) if isinstance(key, int) else dictionary.get(key) 