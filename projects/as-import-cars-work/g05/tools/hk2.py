import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, maximum_filter
def peaks(a, mm, n=8):
    a = a-gaussian_filter(a, 1.6/mm); w = np.hanning(a.shape[0])[:, None]*np.hanning(a.shape[1])[None]; N = 1024; F = np.abs(np.fft.fftshift(np.fft.fft2(a*w, (N, N)))); fr = np.fft.fftshift(np.fft.fftfreq(N, mm)); fx, fy = np.meshgrid(fr, -fr); r = np.hypot(fx, fy); F[(r < .25) | (r > 1.6)] = 0; m = (F == maximum_filter(F, 9)) & (F > 0) & ((fy > 0) | ((fy == 0) & (fx > 0))); i = np.argsort(-F[m])[:n]; return [(round(float(fx[m][j]), 3), round(float(fy[m][j]), 3), round(float(F[m][j]/F.max()), 2)) for j in i]
im = np.asarray(Image.open('b2.jpg').convert('L'), float); mm = .08; X = lambda u: int((u+30)/mm); Y = lambda v: int((50-v)/mm)
import hom, spk, lib as L
