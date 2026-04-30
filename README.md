# Metricas CEI

Dashboard de métricas

## Requisitos

- Docker y Docker Compose
- [ngrok](https://ngrok.com) (para exponer el dashboard públicamente)

## Levantar la aplicación

```bash
docker compose up --build
```

- **Frontend (Streamlit):** http://localhost:8501
- **Backend (FastAPI):** http://localhost:8000

Para detenerla:

```bash
docker compose down
```

## Exponer el dashboard con ngrok

### Activar

Con la aplicación corriendo, ejecutar:

```bash
ngrok http --url=decent-snipping-purchase.ngrok-free.dev 8501
```

El dashboard queda accesible en:
https://decent-snipping-purchase.ngrok-free.dev

### Desactivar

Presionar `Ctrl+C` en la terminal donde corre ngrok.

### Notas

- ngrok debe estar autenticado (`ngrok config add-authtoken <TOKEN>`)
- La URL solo funciona mientras la app y ngrok estén corriendo
- La primera vez que alguien abra el link verá una página intermedia de ngrok donde debe hacer click en "Visit Site"
