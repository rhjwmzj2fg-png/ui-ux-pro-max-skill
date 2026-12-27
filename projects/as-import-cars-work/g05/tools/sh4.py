import sys
from PIL import Image
o, *f = sys.argv[1:]; I = [Image.open(q).convert('RGB') for q in f]; w, h = I[0].size; n = 2; s = Image.new('RGB', (w*n, h*((len(I)+n-1)//n)), 'white'); [s.paste(a.resize((w, h)) if a.size != (w, h) else a, (w*(i % n), h*(i//n))) for i, a in enumerate(I)]; s.save(o, quality=92); print(s.size)
