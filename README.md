# Streamlit + Firestore: Movies Dashboard

## Setup
```bash
pip install -r requirements.txt
streamlit run app.py
```

Configura `FIREBASE_SERVICE_ACCOUNT_JSON` en `.streamlit/secrets.toml` o en la UI de Streamlit Cloud.

## Funcionalidades
- Checkbox para mostrar todos los filmes (header + DataFrame)
- Búsqueda por título (case-insensitive, contains)
- Filtro por director (selectbox) + botón + total encontrados
- Formulario en sidebar para insertar nuevo filme

## Despliegue (Streamlit Cloud)
1. Sube este repo a GitHub
2. Crea la app en https://share.streamlit.io
3. Agrega tus **Secrets** (Service Account JSON)
4. Define `app.py` como entrypoint
