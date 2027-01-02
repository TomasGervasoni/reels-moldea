# Cómo se hace un reel de Moldea

Acá está solo cómo se filma y se publica. Qué se cuenta, formatos, ritmo y límites: `MARCA.md` del repo privado `moldea-voz`; leelo primero.
Hay que tener clonado al lado `TomasGervasoni/moldea-web` (la demo que se filma), también privado.

```bash
cd serie && bash preparar.sh && python3 prueba.py
```

1. Leé `historia.md` y, si la anterior tuvo votación, `./votos.sh NNN`. Gana la opción con más likes; si empatan, A.
2. Escribí `episodios/NNN/episodio.json`.
3. `bash lanzar.sh NNN` graba dos tomas con Gemini (Sadachbia). Van tal cual: Tomás dejó de usar su voz convertida el 1/1/2027.
4. `python3 cortar.py episodios/NNN/episodio.json "episodios/NNN/tomas/voz-dialogo-*.wav" episodios/NNN/voces` elige la toma más clara y la corta por frase. Leé cada renglón: que ninguna palabra haya quedado en la frase vecina ni falte. Claridad de 0.88 o más. Si no da, `partir.py` hace lo mismo probando todo, pero tarda media hora: corrélo en segundo plano.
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

## Se arma sola: guiones por adelantado (desde enero de 2027)

Para no gastar Claude en cada parte, `producir.sh` (flujo `producir.yml`) la arma sola en GitHub Actions la mañana en que sale: lee los votos, graba las voces, corta, filma, controla (claridad 0.88 o más, 720x1280 a 30 fps, cerca de -14 LUFS) y la deja en la cola. Claude solo escribe los guiones, una vez por semana, varios de una vez.
- Cada parte va en `episodios/NNN/`. Si la anterior tiene votación, dos versiones: `episodio-a.json` y `texto-a.txt` (si ganó A), `episodio-b.json` y `texto-b.txt` (si ganó B). Sin votación, `episodio.json` y `texto.txt`.
- Las dos versiones cambian solo el arranque, que cuenta lo elegido, y después se juntan: mismo resto y mismas `opciones`. Así la parte siguiente sirve para los dos caminos y la historia no se abre en ramas.
- `"sin_votos"`: la primera frase para cuando no hubo votos, se empató o no se pudieron leer ("Hoy: …"). Reemplaza la que dice "Ustedes eligieron…". El texto de la publicación nunca nombra un resultado ni una cantidad de votos.
- `"tapa"`: segundo de la portada.
- Antes de subir cada versión, corré `tiempos.py` sin voces y `grabar.py` y mirá la hoja: es el único control con ojos.
- El flujo anota en `historia.md` qué ganó en cada parte hecha sola: leelo antes de escribir la tanda que sigue.
- Si falta el guion de la parte que toca, ese día no sale nada y el flujo falla, y GitHub avisa por mail. Con `PRODUCIR` en `false` (variable del repo) no corre.
