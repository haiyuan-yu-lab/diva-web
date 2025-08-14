from django import template
register = template.Library()


@register.filter
def index(indexable, i):
    return indexable[i]

@register.filter
def mondo_format(value):
    return value.replace(':', '_') if value else ''