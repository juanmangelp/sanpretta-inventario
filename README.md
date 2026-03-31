# San Pretta · Control de Inventario 🛍️

App web para control de stock con escáner de códigos de barra, construida con Streamlit.

## Archivos del proyecto

```
📁 sanpretta_inventario/
   ├── app.py                 ← la aplicación
   ├── logo_sanpretta.png     ← logo (copialo desde la carpeta del .py de escritorio)
   ├── requirements.txt       ← dependencias
   └── README.md
```

## Cómo subir a Streamlit Cloud (gratis)

### 1. Crear cuenta en GitHub
Si no tenés, creá una en https://github.com

### 2. Crear un repositorio nuevo
- Entrá a github.com → New repository
- Nombre: `sanpretta-inventario`
- Público ✓ → Create repository

### 3. Subir los archivos
Arrastrá estos archivos al repositorio:
- `app.py`
- `logo_sanpretta.png`
- `requirements.txt`

### 4. Deploy en Streamlit Cloud
- Entrá a https://share.streamlit.io
- Iniciá sesión con GitHub
- New app → elegí tu repositorio `sanpretta-inventario`
- Main file path: `app.py`
- Deploy! ✓

En 2-3 minutos tenés una URL del tipo:
`https://sanpretta-inventario.streamlit.app`

Esa URL la compartís con tu equipo y listo. Sin instalar nada.

## Uso

1. **Exportar desde Dux** → Stock → Consulta de stock → Exportar
2. **Subir el Excel** en la app web
3. **Escanear** los códigos con el lector (click en el campo y escanear)
4. **Generar reporte** al terminar → descarga automática del Excel
