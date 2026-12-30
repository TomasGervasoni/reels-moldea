"""Corta una toma en una pista por frase, rápido: propone por silencios y largo esperado, y escucha cada frase una vez.
Uso: cortar.py episodio.json "tomas/*.wav" CARPETA. Elige la toma más clara. Si da menos de 0.88, usá partir.py, que prueba todo pero tarda media hora."""
import sys, json, glob, difflib, os, numpy as np, soundfile as sf
from oido import oye, lim
def tramos(x, k):
    """Pedazos con voz, en centésimas, separados por silencios de 80 ms o más."""
    e = np.sqrt(np.array([np.mean(x[j:j+k]**2) for j in range(0, len(x)-k, k)])); v = e > .02*np.percentile(e, 95); r = []
    for i in np.flatnonzero(v):
        if r and i-r[-1][1] < 8: r[-1][1] = i+1
        else: r.append([i, i+1])
    return [(a, b) for a, b in r if b-a > 5]
def repartir(seg, frases):
    """Qué tramos lleva cada frase: que dure lo que se espera por sus letras y que se corte en los silencios largos."""
    M, N = len(seg), len(frases); letras = [len(lim(f).replace(" ", "")) for f in frases]; r = sum(b-a for a, b in seg)/sum(letras); B = {(0, 0): (0, None)}
    for n in range(N):
        for a in range(M):
            if (a, n) not in B: continue
            for b in range(a, M):
                habla = sum(q-p for p, q in seg[a:b+1]); hueco = seg[b+1][0]-seg[b][1] if b+1 < M else 100
                p = B[a, n][0]+3*abs(np.log(habla/(letras[n]*r)))-min(hueco, 60)/30
                if (b+1, n+1) not in B or p < B[b+1, n+1][0]: B[b+1, n+1] = (p, a)
    if (M, N) not in B: return None
    c, m = [], M
    for n in range(N, 0, -1): a = B[m, n][1]; c.append((a, m)); m = a
    return c[::-1]
if __name__ == "__main__":
    frases, mejor = [c["dice"][2] for c in json.load(open(sys.argv[1], encoding="utf-8"))["cortes"]], None
    for f in sorted(glob.glob(sys.argv[2])):
        x, h = sf.read(f, dtype="float32"); x = x if x.ndim == 1 else x.mean(1); k = h//100; seg = tramos(x, k); c = repartir(seg, frases); print("==", f)
        if not c: print("no se pudo cortar"); continue
        ys, ps = [], []
        for (a, b), s in zip(c, frases):
            y = np.concatenate([x[max(0, p*k-3*k):q*k+(5*k if i == b-1 else max(0, min(seg[i+1][0]-q, 16)*k-3*k))] for i, (p, q) in enumerate(seg[a:b], a)]); z = h//100;  # pausas de adentro: 0,16 s como mucho
            y[:z] *= np.linspace(0, 1, z); y[-z:] *= np.linspace(1, 0, z)
            t = oye(np.pad(y, (h//4, h//2)), h); p = difflib.SequenceMatcher(None, lim(t), lim(s)).ratio(); ys.append(y); ps.append(p); print(f"   {p:.2f} {s} -> {t}")
        print(f"claridad {np.mean(ps):.2f}, la peor {min(ps):.2f}")
        if not mejor or np.mean(ps) > mejor[0]: mejor = (np.mean(ps), ys, h, f)
    if not mejor: raise SystemExit("ninguna toma se pudo cortar")
    os.makedirs(sys.argv[3], exist_ok=True); print("elegida", mejor[3])
    for n, y in enumerate(mejor[1]): sf.write(f"{sys.argv[3]}/voz-{n:02}.wav", y, mejor[2])
