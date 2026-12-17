"""Telegram export order: photo_<N>_<YYYY-MM-DD_HH-MM-SS>.jpg -> (timestamp, N); other names after, by name."""
import re
PAT = re.compile(r'^photo_(?:(\d+)_)?(\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2})', re.I)
def order_key(name):
    m = PAT.match(name)
    if m: return (0, m.group(2), int(m.group(1) or 0), name)
    return (1, '', 0, name.lower())
