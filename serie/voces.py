"""Graba la charla entera en un solo pedido a Gemini (uno o dos personajes). Uso: voces.py episodio.json CARPETA. Corre en GitHub Actions."""
import base64, json, os, re, sys, wave
from pathlib import Path
TONO = "acento rioplatense de Argentina, voz natural"
def cuerpo(e, modelo):
    turnos, voces = [c["dice"] for c in e["cortes"]], e["gemini"]
    assert 1 <= len(voces) <= 2 and {q for q, _, _ in turnos} <= voces.keys(), "uno o dos personajes, todos con voz"
    solo = len(voces) == 1
    habla = [{"voice": v} if solo else {"speaker": q, "voice": v} for q, v in voces.items()]
    if "3.8" not in modelo:
        return {"input": e["direccion"] + "\n\n" + "\n".join(f if solo else f"{q}: {f}" for q, _, f in turnos), "generation_config": {"speech_config": habla}}
    nota = lambda q, m: {"type": "speech_metadata", "style": f"{TONO}, {m}", **({} if solo else {"speaker": q})}
    if solo:  # un narrador: todo en un texto, para que no cambie el tono entre frases
        partes = [{"type": "text", "text": " ".join(f for _, _, f in turnos), "annotations": [nota(*turnos[0][:2])]}]
    else:
        partes = [{"type": "text", "text": f, "annotations": [nota(q, m)]} for q, m, f in turnos]
    return {"input": [{"type": "user_input", "content": partes}], "generation_config": {"speech_config": habla if solo else {"speakers": habla}}}
def main(archivo, destino, tomas=2):
    import requests
    e, destino, listas = json.loads(Path(archivo).read_text(encoding="utf-8")), Path(destino), 0
    destino.mkdir(parents=True, exist_ok=True)
    for modelo in ("gemini-3.8-flash-tts", "gemini-3.1-flash-tts-preview", "gemini-2.5-pro-preview-tts", "gemini-3.8-flash-lite-tts"):
        while listas < tomas:
            r = requests.post("https://generativelanguage.googleapis.com/v1beta/interactions", headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]}, json={"model": modelo, "response_format": {"type": "audio"}, **cuerpo(e, modelo)}, timeout=300)
            datos = [b for p in r.json().get("steps", []) for b in p.get("content", []) if b.get("data")] if r.ok else []
            if not datos: print(f"::warning::{modelo} {r.status_code}: {r.text[:260]}"); break
            crudo, f = base64.b64decode(datos[0]["data"]), destino / f"voz-dialogo-{listas}.wav"
            if crudo[:4] == b"RIFF": f.write_bytes(crudo)
            else:
                with wave.open(str(f), "wb") as w: w.setparams((1, 2, int((re.search(r"rate=(\d+)", datos[0].get("mime_type", "")) or [0, 24000])[1]), 0, "NONE", "")); w.writeframes(crudo)
            listas += 1; print("Voces de", modelo, flush=True)
    if not listas: raise SystemExit("Error: ningún modelo de Gemini tiene cupo ahora")
if __name__ == "__main__": main(*sys.argv[1:3])
