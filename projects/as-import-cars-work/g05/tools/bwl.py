import numpy as np, sys
from PIL import Image
from scipy.ndimage import gaussian_filter, maximum_filter
im = np.asarray(Image.open('b3.png').convert('L'), float); mm = .1
def peaks(a, n=6):
    a = a-gaussian_filter(a, 6/mm); w = np.hanning(a.shape[0])[:, None]*np.hanning(a.shape[1])[None]; N = 2048; F = np.abs(np.fft.fftshift(np.fft.fft2(a*w, (N, N)))); fr = np.fft.fftshift(np.fft.fftfreq(N, mm)); fx, fy = np.meshgrid(fr, fr); r = np.hypot(fx, fy); F[(r < .06) | (r > .5)] = 0; m = (F == maximum_filter(F, 9)) & (F > 0) & ((fy > 0) | ((fy == 0) & (fx > 0))); i = np.argsort(-F[m])[:n]; return [(round(float(fx[m][j]), 4), round(float(fy[m][j]), 4), round(float(F[m][j]/F.max()), 2)) for j in i]
for b in ((-125, -75, 620, 700), (70, 120, 620, 700), (-150, -100, 600, 650), (100, 150, 600, 650)): print(b, peaks(im[int((b[2]-575)/mm):int((b[3]-575)/mm), int((b[0]+180)/mm):int((b[1]+180)/mm)]))
