from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """Gets the value from a dictionary by stringified key (for product.id lookup)."""
    return dictionary.get(str(key), 0)
