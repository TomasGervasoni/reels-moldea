# Cómo se hace un reel de Moldea

Acá está solo cómo se filma y se publica. Qué se cuenta, formatos, ritmo y límites: `MARCA.md` del repo privado `moldea-voz`; leelo primero.
Hay que tener clonados al lado `TomasGervasoni/moldea-web` (la demo que se filma) y `TomasGervasoni/moldea-voz` (la voz). Los dos son privados.

```bash
cd serie && bash preparar.sh && python3 prueba.py && bash ../../moldea-voz/preparar.sh
```

1. Leé `historia.md` y, si la anterior tuvo votación, `./votos.sh NNN`. Gana la opción con más likes; si empatan, A.
2. Escribí `episodios/NNN/episodio.json`.
3. `bash lanzar.sh NNN` graba dos tomas. Pasá cada una a la voz de Tomás: `python3 ../../moldea-voz/convertir.py episodios/NNN/tomas/voz-dialogo-0.wav /tmp/voz/NNN-0.wav` (y la 1).
4. `python3 cortar.py episodios/NNN/episodio.json "/tmp/voz/NNN-*.wav" episodios/NNN/voces` elige la toma más clara y la corta por frase. Leé cada renglón: que ninguna palabra haya quedado en la frase vecina ni falte. Claridad de 0.88 o más. Si no da, `partir.py` hace lo mismo probando todo, pero tarda media hora: corrélo en segundo plano.
5. `python3 tiempos.py episodios/NNN && python3 grabar.py episodios/NNN ../../moldea-web/index.html`. Mirá `hoja.png` y corregí lo que avise con OJO.
6. Escribí `texto.txt` (modelo: el de la 001): gancho, una o dos líneas, "Votá A o B en los comentarios" si hay opciones, "Link en la bio", "Animación y voz hechas con IA" y hasta 7 hashtags.
7. `bash guardar.sh NNN`: queda en la rama `cola` y sale sola. Si algo no pasó el control, no lo guardes: es preferible que un día no salga.
8. Agregá el renglón en `historia.md` y subí a `main` solo `episodio.json`, `texto.txt`, `historia.md` y, si dibujaste una escena nueva, `escenas.js`.

**Este repo es público:** nunca claves, audios de Tomás ni su voz convertida suelta.

## Publicación

- `publicar.yml` publica una por día en Instagram y Facebook, cerca de las 12:30 de Argentina, en orden de carpeta. Anota en `publicados.csv` y no repite.
- Solo funciona con la variable `PUBLICAR` en `true`. Para frenar, `false`.
- Secrets: `GEMINI_API_KEY` (voces) y `META_TOKEN`. La clave de Meta tiene que ver una sola página, la de Moldea; si ve otra, no publica.
- Cada reel termina con A o B, y el siguiente sigue la que ganó.
- **Reels de prueba** (los ven primero los que no siguen la cuenta): `"prueba": true` en `episodio.json`. Instagram pide 200 seguidores; con menos sale como reel normal. `votos.sh` muestra cuántos hay. Al llegar a 200, avisale a Tomás en el mensaje del día; no lo actives sin que él lo pida. Nunca se probó publicar uno.
- **Si la voz de Tomás no se puede hacer** (falla `preparar.sh` o `convertir.py`, o alguna frase no se entiende ni con la otra toma), usá las tomas de Gemini tal cual salen de `lanzar.sh`. Lo pidió él: mejor con la voz de Gemini que no publicar.
