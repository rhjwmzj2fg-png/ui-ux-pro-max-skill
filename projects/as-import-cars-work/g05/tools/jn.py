# склеить снимки в ряд: jn.py выход a.jpg b.jpg …
import sys
from PIL import Image
a = [Image.open(f).convert('RGB') for f in sys.argv[2:]]; g = Image.new('RGB', (sum(q.width for q in a), max(q.height for q in a)), 'white'); x = 0
for q in a: g.paste(q, (x, 0)); x += q.width
g.save(sys.argv[1], quality=91); print(g.size)
