# Organizador de archivos

Script en Python que ordena una carpeta (por ejemplo Descargas) en subcarpetas por materia. Si un archivo no coincide con ninguna materia, lo manda a una carpeta según su tipo: documentos, imágenes, código, etc.

Lo hice porque mi carpeta de la universidad se llenaba de PDFs con nombres como `Taller_arboles_binarios.pdf` o `informe-triggers-BD.docx` y buscar algo me tomaba más tiempo del necesario.

## Cómo se usa

Necesitas Python 3.8 o más nuevo. No hay que instalar nada.

```
python organizador.py ~/Descargas
```

Ese comando solo muestra lo que haría, sin mover nada:

```
Taller_arboles_binarios.pdf  ->  Estructura de datos/
informe-triggers-BD.docx  ->  Base de datos/
foto.png  ->  Imagenes/

Simulacion: 3 archivos. Usa --aplicar para moverlos.
```

Cuando el resultado te convenza:

```
python organizador.py ~/Descargas --aplicar
```

Si algo no quedó como querías:

```
python organizador.py ~/Descargas --deshacer
```

El script guarda un registro de los movimientos en la propia carpeta (`.organizador_log.json`) y con eso devuelve cada archivo a su lugar. Al deshacer también borra las carpetas que quedaron vacías.

### Ordenar también por fecha

Con `--por-fecha` cada carpeta se divide en subcarpetas `AAAA-MM`, según la fecha de modificación del archivo:

```
python organizador.py ~/Descargas --por-fecha --aplicar
```

```
Base de datos/2026-12/informe-triggers-BD.docx
Imagenes/2026-11/foto.png
```

## Configurar tus materias

Las materias y sus palabras clave están en `materias.json`:

```json
{
  "Base de datos": ["bd", "sql", "oracle", "trigger"],
  "Ingles": ["ingles", "english"]
}
```

Un archivo va a la primera materia cuyas palabras aparezcan en su nombre. La búsqueda ignora mayúsculas y tildes, y trata `_` y `-` como espacios. Se puede usar otro archivo con `--materias mis_materias.json`.

## Pruebas

Las pruebas usan `pytest` y trabajan sobre carpetas temporales, así que no tocan tus archivos:

```
pip install pytest
python -m pytest
```

Cubren la búsqueda de materias, el orden por tipo y por fecha, los nombres repetidos y que aplicar y luego deshacer deje la carpeta igual que al principio.

## Detalles

- Solo ordena los archivos que están directamente en la carpeta, no entra a subcarpetas.
- No toca archivos ocultos ni a sí mismo.
- Si ya existe un archivo con el mismo nombre en el destino, agrega `(1)`, `(2)`, etc. y no sobrescribe nada.

## Ideas pendientes

- Leer la materia desde una etiqueta en el nombre, por ejemplo `[BD] taller 3.pdf`.
- Avisar de archivos duplicados comparando su contenido.
