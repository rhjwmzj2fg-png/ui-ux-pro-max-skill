// Small maths shared by the modules.
export const TAU = Math.PI * 2, DEG = Math.PI / 180;
export const clamp = (x, a, b) => (x < a ? a : x > b ? b : x);
export const clamp01 = (x) => (x < 0 ? 0 : x > 1 ? 1 : x);
export const mix = (a, b, t) => a + (b - a) * t;
export const sstep = (t) => t * t * (3 - 2 * t);
export const smoother = (t) => t * t * t * (t * (6 * t - 15) + 10);
export const smoothstep = (a, b, x) => sstep(clamp01((x - a) / (b - a)));
export const easeInOut = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
export const outCubic = (t) => 1 - (1 - t) * (1 - t) * (1 - t);
export const outExpo = (t) => (t >= 1 ? 1 : 1 - Math.pow(2, -10 * t));
// min and max with a rounded corner about k wide; never past the hard limit
export const softMin = (a, b, k) => (a + b - Math.sqrt((a - b) * (a - b) + k * k)) / 2;
export const softMax = (a, b, k) => (a + b + Math.sqrt((a - b) * (a - b) + k * k)) / 2;
