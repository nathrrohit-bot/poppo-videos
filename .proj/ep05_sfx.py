"""Poppo Ep5 - Birthday Candle: synthesized SFX + music (all original, made in code)"""
import numpy as np, wave
SR = 44100; DUR = 17.0
out = np.zeros(int(SR * DUR))
rng = np.random.default_rng(5)
def add(t, sig, g=1.0):
    i = int(t * SR); n = min(len(sig), len(out) - i); out[i:i + n] += sig[:n] * g
def T(d): return np.arange(int(SR * d)) / SR
def env(d, a=0.008, r=None):
    x = T(d); return np.minimum(1, x / a) * np.exp(-x / (r or d / 4))
def tone(f, d, r=None): return np.sin(2 * np.pi * f * T(d)) * env(d, r=r)
def fsweep(f): return np.sin(2 * np.pi * np.cumsum(f) / SR)
def noise(d, r): return rng.standard_normal(int(SR * d)) * env(d, r=r)
def lp(x, a):
    y = np.zeros_like(x)
    for i in range(1, len(x)): y[i] = y[i - 1] + a * (x[i] - y[i - 1])
    return y
def saw(f, d):
    ph = np.cumsum(np.full(int(SR * d), f) if np.isscalar(f) else f) / SR
    return 2 * (ph % 1) - 1
def bell(d): x = T(d); return np.sin(np.pi * np.minimum(1, x / d))
def voice(t, syll, base=170, g=0.3, angry=False):
    for dt, d, pitch in syll:
        x = T(d); f = base * pitch * (1 + 0.06 * np.sin(2 * np.pi * 6 * x))
        add(t + dt, lp(saw(f, d), 0.3 if angry else 0.18) * np.sin(np.pi * np.minimum(1, x / d)) ** 0.6, g)
def coo(t, g=0.4, low=1.0, d=0.45, wob=28):
    x = T(d); f = (380 + 120 * np.sin(np.pi * x / d)) * low * (1 + 0.15 * np.sin(2 * np.pi * wob * x))
    add(t, fsweep(f) * np.sin(np.pi * x / d) ** 1.5, g)
def flap(t, n=4, g=0.35, gap=0.07):
    for k in range(n): add(t + k * gap, lp(noise(0.06, 0.015), 0.45), g)
def blow(t, d=0.3, g=0.3, a=0.25):
    add(t, lp(rng.standard_normal(int(SR * d)), a) * bell(d) ** 0.7, g)
def poof(t, g=0.25):   # candle out
    add(t, lp(noise(0.12, 0.03), 0.15), g)
def fwip(t, g=0.25):   # candle relights
    x = T(0.18); add(t, fsweep(500 * 2 ** (x * 12)) * bell(0.18), g * 0.5)
    add(t + 0.02, lp(noise(0.15, 0.05), 0.5), g)
    add(t + 0.12, tone(2400, 0.2, r=0.05), 0.08)

# --- party music (toy piano + oom-pah), 132 bpm, stops at "Wait." (9.4) ---
beat = 60 / 132
bass = [261.6, 196.0, 261.6, 196.0, 174.6, 261.6, 196.0, 246.9]
mel = [523, 523, 587, 523, 698, 659, 0, 0, 523, 523, 587, 523, 784, 698, 0, 0]
k = 0
while k * beat < 9.35:
    t = k * beat
    add(t, tone(bass[(k // 2) % 8] / 2, 0.3, r=0.1), 0.2)
    if k % 2 == 1:
        for f in (392.0, 523.3, 659.3): add(t, tone(f, 0.14, r=0.04), 0.035)
    f = mel[k % 16]
    if f: add(t, tone(f, 0.3, r=0.08) + 0.3 * tone(f * 2, 0.3, r=0.03), 0.065)
    k += 1
# 0-1.6 claps + happy hum
for i in range(4): add(0.12 + i * 0.45, lp(noise(0.05, 0.01), 0.7), 0.3)
voice(0.3, [(0, 0.2, 1.6), (0.25, 0.25, 1.9)], g=0.12)
# inhale + first blow
x = T(0.7); add(1.65, lp(rng.standard_normal(len(x)), 0.08) * x / 0.7, 0.25)
blow(2.4); poof(2.55)
voice(2.75, [(0, 0.3, 2.0)], g=0.18)                       # "yay"
fwip(3.1, 0.3); voice(3.25, [(0, 0.22, 2.4)], g=0.25, angry=True)
for b in (3.7, 4.3, 4.9):
    blow(b, 0.28, 0.32, 0.35); poof(b + 0.15, 0.2); fwip(b + 0.45, 0.28)
voice(4.05, [(0, 0.1, 1.3), (0.12, 0.1, 1.6)], g=0.22, angry=True)
voice(4.62, [(0, 0.1, 1.5), (0.12, 0.12, 1.2)], g=0.22, angry=True)
# idea ding + the big inhale (rising stretch)
for i, f in enumerate((1319, 1760)): add(5.42 + i * 0.08, tone(f, 0.35, r=0.1), 0.14)
x = T(1.6); add(5.95, lp(rng.standard_normal(len(x)), 0.06) * (x / 1.6), 0.3)
add(5.95, fsweep(150 * 2 ** (x * 1.6)) * bell(1.6) ** 0.5 * 0.5, 0.12)
for i in range(6): add(7.0 + i * 0.1, tone(1600 + i * 120, 0.05, r=0.02), 0.05)   # strain squeaks
# WHOOSH
blow(7.6, 0.6, 0.7, 0.5); add(7.6, lp(noise(0.8, 0.3), 0.2), 0.35); poof(7.72, 0.3)
x = T(0.5); add(7.8, fsweep(900 * 2 ** (x * 2.5)) * bell(0.5) * 0.4, 0.15)      # hat flies off
# cheer
voice(8.1, [(0, 0.25, 1.8), (0.3, 0.35, 2.2)], g=0.22)
for i, f in enumerate((1047, 1319, 1568, 2093)): add(8.15 + i * 0.06, tone(f, 0.5, r=0.12), 0.1)
# 9.4 relight in silence
fwip(9.4, 0.4)
x = T(0.6); add(9.55, lp(saw(np.linspace(220, 150, len(x)), 0.6), 0.15) * bell(0.6), 0.15)   # deflated "ohh"
# pigeon arrives
flap(9.6, 8, 0.3, 0.07); add(10.2, tone(1400, 0.05, r=0.02), 0.15)
add(10.45, lp(noise(0.1, 0.03), 0.4), 0.18); poof(10.55, 0.15)   # tiny "pff"
coo(10.85, 0.32, 1.1)
voice(11.0, [(0, 0.35, 2.4)], g=0.25, angry=True)
# pecks: 9 crunchy pecks 11.6-13.4
for i in range(9):
    add(11.6 + i * 0.2 + 0.04, tone(2300, 0.03, r=0.008) + tone(1500, 0.03, r=0.008), 0.25)
    add(11.6 + i * 0.2 + 0.05, lp(noise(0.04, 0.01), 0.6), 0.12)
x = T(0.9); add(12.3, lp(saw(np.linspace(190, 120, len(x)), 0.9), 0.12) * bell(0.9), 0.15)   # sad groan
# hat falls (slide whistle) + POMF
x = T(0.6); add(13.4, fsweep(1500 * 2 ** (-x * 3)) * bell(0.6) ** 0.3, 0.1)
add(14.0, lp(noise(0.15, 0.04), 0.2), 0.35); coo(14.15, 0.3, 1.2)
# tiny music-box birthday-ish tune (original) for the pigeon
mb = [784, 784, 880, 784, 1047, 988]
for i, f in enumerate(mb): add(14.3 + i * 0.22, tone(f, 0.35, r=0.13), 0.07)
# final relight
fwip(15.45, 0.4)
# end sting
add(16.45, tone(587, 0.5, r=0.2) + tone(740, 0.5, r=0.2) + tone(880, 0.5, r=0.2), 0.2)

out /= np.abs(out).max() * 1.12
st = np.int16(np.repeat(out[:, None], 2, axis=1) * 32767)
w = wave.open('sfx.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
print('ok')
