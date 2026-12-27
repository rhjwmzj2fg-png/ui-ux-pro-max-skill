# python sheet.py куда.jpg столбцов масштаб файлы...
import sys
from PIL import Image
o, n, k = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]); a = [Image.open(f) for f in sys.argv[4:]]; w, h = a[0].size; r = -(-len(a)//n); s = Image.new('RGB', (w*n, h*r)); [s.paste(q, ((i % n)*w, (i//n)*h)) for i, q in enumerate(a)]; s.resize((round(w*n*k), round(h*r*k)), Image.LANCZOS).save(o, quality=90)
