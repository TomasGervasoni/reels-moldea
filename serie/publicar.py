"""Publica la parte que sigue en Instagram y en Facebook. Como mucho una por día. Uso: publicar.py CARPETA_CON_NNN | publicar.py votos NNN. Corre en GitHub Actions."""
import csv, json, os, sys, time
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
V, GRAPH, REGISTRO = "v26.0", "https://graph.facebook.com/v26.0", Path(__file__).with_name("publicados.csv")
def siguiente(filas, hoy):
    """Número de carpeta que toca, o None si hoy ya salió una."""
    return None if any(f["fecha"] == hoy for f in filas) else max((int(f["carpeta"]) for f in filas), default=0) + 1
def gana(a, b):
    """La opción con más likes en Instagram. Empate: A."""
    return "b" if b > a else "a"
def comentar(ig, opciones):
    """Un comentario de la cuenta por opción; devuelve sus números. Si falla, el reel ya salió y no se toca."""
    ids = []
    for l, icono in (("a", "🅰️"), ("b", "🅱️")):
        try: ids.append(api("POST", f"{ig}/comments", message=f"{icono} {opciones[l]}\n❤️ Dale like a este comentario para votarla")["id"])
        except Exception as e: print(f"::warning::no se pudo comentar la opción {l}: {e}"); ids.append("")
    return ids
def opciones_de(e):
    """Las opciones están en el corte que las muestra: ["A", "B"]. Sin opciones, el reel sale sin votación."""
    o = next((c["opciones"] for c in e["cortes"] if c.get("opciones")), None); return dict(zip("ab", o)) if o else None
def votos(carpeta):
    with REGISTRO.open(encoding="utf-8") as f: fila = next((x for x in csv.DictReader(f) if x["carpeta"] == carpeta), None)
    assert fila, f"la carpeta {carpeta} no está publicada"
    a, b = (api("GET", fila[k], fields="like_count").get("like_count", 0) if fila[k] else 0 for k in ("opcion_a", "opcion_b"))
    print(f"VOTOS {carpeta}: A {a}, B {b}. Gana {gana(a, b).upper()}")
    try: print(f"VOTOS seguidores: {seguidores(cuentas()[1])}")
    except Exception as e: print(f"::warning::no se pudieron leer los seguidores: {e}")
def api(metodo, ruta, **datos):
    import requests
    r = requests.request(metodo, f"{GRAPH}/{ruta}", headers={"Authorization": f"Bearer {os.environ['META_TOKEN']}"}, **{"params" if metodo == "GET" else "data": datos}, timeout=60)
    if not r.ok: raise RuntimeError(f"Meta {r.status_code}: {r.text[:400]}")
    return r.json()
def cuentas():
    """La única página que ve la clave y su Instagram. Si viera más de una, no publica: podría ser la marca equivocada."""
    p = api("GET", "me/accounts", fields="name,instagram_business_account")["data"]
    if len(p) != 1 or "instagram_business_account" not in p[0]: raise SystemExit(f"Error: la clave tiene que ver una sola página con Instagram vinculado; ve: {[x['name'] for x in p]}")
    return p[0]["id"], p[0]["instagram_business_account"]["id"]
def subir(url, token, video):
    import requests
    r = requests.post(url, data=video, timeout=300, headers={"Authorization": f"OAuth {token}", "offset": "0", "file_size": str(len(video))})
    if not r.ok: raise RuntimeError(f"Meta no aceptó el video, {r.status_code}: {r.text[:300]}")
def seguidores(cuenta): return api("GET", cuenta, fields="followers_count").get("followers_count", 0)
def de_prueba(pedida, cuantos):
    """Reel de prueba: lo ven primero los que no siguen la cuenta, y si anda bien Instagram lo pasa a todos. Pide 200 seguidores; con menos sale normal."""
    return {"trial_params": json.dumps({"graduation_strategy": "SS_PERFORMANCE"})} if pedida and cuantos >= 200 else {}
def instagram(cuenta, video, texto, tapa, prueba=False):
    import requests
    extra = de_prueba(prueba, seguidores(cuenta) if prueba else 0)
    portada = {"cover_url": tapa} if tapa and requests.head(tapa, timeout=30).ok else {"thumb_offset": "1000"}  # la tapa diseñada solo se puede leer si el repo es público
    for intento in range(4):  # la subida a veces falla del lado de Instagram: cada intento usa un contenedor nuevo y nada se publica hasta el final
        cont = api("POST", f"{cuenta}/media", media_type="REELS", upload_type="resumable", caption=texto, is_ai_generated="true", **portada, **extra)["id"]
        try: subir(f"https://rupload.facebook.com/ig-api-upload/{V}/{cont}", os.environ["META_TOKEN"], video); break
        except RuntimeError as e:
            print(f"::warning::intento {intento + 1}: {e}")
            if intento == 3: raise
            time.sleep(30)
    for _ in range(40):
        estado = api("GET", cont, fields="status_code")["status_code"]
        if estado == "FINISHED": break
        if estado in ("ERROR", "EXPIRED"): raise RuntimeError(f"Instagram no pudo procesar el video ({estado})")
        time.sleep(15)
    else: raise RuntimeError("Instagram tardó demasiado")
    return api("POST", f"{cuenta}/media_publish", creation_id=cont)["id"]
def facebook(pagina, video, texto):
    import requests
    token = api("GET", pagina, fields="access_token")["access_token"]
    def paso(**d):
        r = requests.post(f"{GRAPH}/{pagina}/video_reels", headers={"Authorization": f"Bearer {token}"}, data=d, timeout=60)
        if not r.ok: raise RuntimeError(f"Facebook {r.status_code}: {r.text[:400]}")
        return r.json()
    ini = paso(upload_phase="start"); subir(ini["upload_url"], token, video)
    paso(upload_phase="finish", video_id=ini["video_id"], video_state="PUBLISHED", description=texto); return ini["video_id"]
def main(cola):
    with REGISTRO.open(encoding="utf-8") as f: filas = list(csv.DictReader(f))
    hoy = str(datetime.now(ZoneInfo("America/Argentina/Cordoba")).date()); n = siguiente(filas, "" if os.environ.get("FORZAR") else hoy)
    if n is None: return print("hoy ya salió una")
    c = Path(cola) / f"{n:03}"
    if not (c / "video.mp4").exists(): return print(f"::warning::la carpeta {n:03} todavía no está lista")
    texto, video = (c / "texto.txt").read_text(encoding="utf-8").strip(), (c / "video.mp4").read_bytes()
    assert texto and len(texto) <= 2200, "falta el texto o es demasiado largo"
    e = json.loads((c / "episodio.json").read_text(encoding="utf-8")); opciones = opciones_de(e); fb = ""; falla = False
    pagina, cuenta = cuentas(); ig = instagram(cuenta, video, texto, f"https://raw.githubusercontent.com/{os.environ['GITHUB_REPOSITORY']}/cola/{n:03}/portada.jpg", e.get("prueba"))
    try: fb = facebook(pagina, video, texto)
    except Exception as e: print(f"::error::salió en Instagram pero no en Facebook (reintentar con la opción facebook): {e}"); falla = True
    with REGISTRO.open("a", newline="", encoding="utf-8") as f: csv.writer(f).writerow([hoy, f"{n:03}", ig, fb, *(comentar(ig, opciones) if opciones else ("", ""))])
    print("Publicado", n, api("GET", ig, fields="permalink")["permalink"])
    if falla: sys.exit(1)  # corrida en rojo: GitHub avisa por mail
def solo_facebook(cola, n):
    """Reintenta por Meta el Facebook de una parte ya publicada en Instagram que quedó sin Facebook."""
    n = f"{int(n):03}"
    with REGISTRO.open(encoding="utf-8") as f: filas = list(csv.DictReader(f))
    fila = next(x for x in filas if x["carpeta"] == n); assert not fila["facebook"], f"la {n} ya tiene Facebook"
    c = Path(cola) / n
    fila["facebook"] = facebook(cuentas()[0], (c / "video.mp4").read_bytes(), (c / "texto.txt").read_text(encoding="utf-8").strip())
    with REGISTRO.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, filas[0].keys()); w.writeheader(); w.writerows(filas)
    print("Facebook", n, fila["facebook"])
if __name__ == "__main__": solo_facebook(*sys.argv[2:4]) if sys.argv[1] == "facebook" else votos(sys.argv[2]) if sys.argv[1] == "votos" else main(sys.argv[1])
