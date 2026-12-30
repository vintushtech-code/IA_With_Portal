from django import template

register = template.Library()


@register.filter
def inr(value):
    """Format a number with Indian comma grouping (e.g. 8632000 -> 86,32,000)."""
    try:
        num = int(round(float(value)))
    except (TypeError, ValueError):
        return value
    sign = '-' if num < 0 else ''
    s = str(abs(num))
    if len(s) <= 3:
        return f'{sign}{s}'
    last3 = s[-3:]
    rest = s[:-3]
    parts = []
    while len(rest) > 2:
        parts.insert(0, rest[-2:])
        rest = rest[:-2]
    if rest:
        parts.insert(0, rest)
    return f'{sign}{",".join(parts)},{last3}'
