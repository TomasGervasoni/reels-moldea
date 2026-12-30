# Cómo se hace un reel de Moldea

Qué se cuenta, formatos, ritmo y límites: skill `reels-moldea`. Acá está solo cómo se filma y se publica.
La demo se filma de `TomasGervasoni/moldea-web` (repo privado): hay que tenerlo clonado al lado.

```bash
cd serie && bash preparar.sh && python3 prueba.py
```

1. Leé `historia.md` y, si la anterior tuvo votación, `./votos.sh NNN`. Gana la opción con más likes; si empatan, A.
2. Escribí `episodios/NNN/episodio.json`.
3. `./lanzar.sh NNN` graba las voces.
4. `python3 partir.py episodios/NNN/episodio.json "episodios/NNN/tomas/voz-dialogo-*.wav" episodios/NNN/voces`. Claridad de 0.88 o más.
5. `python3 tiempos.py episodios/NNN && python3 grabar.py episodios/NNN ../../moldea-web/index.html`. Mirá `hoja.png` y corregí lo que avise con OJO.
6. Escribí `texto.txt`: gancho, una o dos líneas, "Votá A o B en los comentarios" si hay opciones, "Link en la bio", "Animación y voz hechas con IA" y hasta 7 hashtags.
7. Con el OK de Tomás, `./guardar.sh NNN`: queda en la rama `cola`.
8. Agregá el renglón en `historia.md` y subí a `main` solo `episodio.json`, `texto.txt` e `historia.md`.

**Este repo es público:** nunca claves, audios de Tomás ni su voz convertida suelta.

## Publicación

- `publicar.yml` publica hasta dos por día en Instagram y Facebook, cerca de las 12:30 y las 19:30 de Argentina, en orden de carpeta. Anota en `publicados.csv` y no repite.
- Solo funciona con la variable `PUBLICAR` en `true`. Para frenar, `false`.
- Secrets: `GEMINI_API_KEY` (voces) y `META_TOKEN`. La clave de Meta tiene que ver una sola página, la de Moldea; si ve otra, no publica.
- Un reel por día lleva A o B y el otro va suelto, para que haya tiempo de votar.
