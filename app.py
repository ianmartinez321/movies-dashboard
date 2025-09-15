import os, json, time
import pandas as pd
import streamlit as st
import firebase_admin
from firebase_admin import credentials, firestore

st.set_page_config(page_title="Movies Dashboard", page_icon="🎬", layout="wide")

# ---------- Firebase Init ----------
def init_firebase():
    # Streamlit Cloud: secrets
    json_blob = st.secrets.get("FIREBASE_SERVICE_ACCOUNT_JSON", None)
    if json_blob:
        cred = credentials.Certificate(json.loads(json_blob))
    else:
        # Local por archivo
        path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        if not path or not os.path.exists(path):
            st.error("Configura FIREBASE_SERVICE_ACCOUNT_JSON o GOOGLE_APPLICATION_CREDENTIALS")
            st.stop()
        cred = credentials.Certificate(path)
    if not firebase_admin._apps:
        firebase_admin.initialize_app(cred)
    return firestore.client()

@st.cache_resource(show_spinner=False)
def get_db_client():
    return init_firebase()

db = get_db_client()
COLLECTION = "movies"

# ---------- Data Loader ----------
@st.cache_data(show_spinner=False)
def load_movies_df():
    docs = db.collection(COLLECTION).stream()
    rows = []
    for d in docs:
        doc = d.to_dict()
        doc["_id"] = d.id
        rows.append(doc)
    if not rows:
        return pd.DataFrame(columns=["_id"])
    return pd.DataFrame(rows)

df = load_movies_df()

# ---------- Sidebar UI ----------
st.sidebar.header("🎛️ Controles")
show_all = st.sidebar.checkbox("Mostrar todos los filmes", value=True)

st.sidebar.subheader("🔎 Búsqueda por título (contains, case-insensitive)")
title_query = st.sidebar.text_input("Escribe parte del título")
if st.sidebar.button("Buscar por título"):
    if title_query:
        mask = df["title"].astype(str).str.contains(title_query, case=False, na=False)
        st.session_state.filtered = df[mask].copy()
        st.session_state.filter_desc = f"Título contiene: '{title_query}'"
    else:
        st.session_state.filtered = df.copy()
        st.session_state.filter_desc = "Sin filtro"

st.sidebar.subheader("🎬 Filtrar por director")
directors = sorted(df["director"].dropna().astype(str).unique().tolist()) if "director" in df.columns else []
selected_director = st.sidebar.selectbox("Selecciona director", options=["(Todos)"] + directors)
if st.sidebar.button("Filtrar director"):
    if selected_director != "(Todos)":
        mask = df["director"].astype(str).eq(selected_director)
        st.session_state.filtered = df[mask].copy()
        st.session_state.filter_desc = f"Director: {selected_director}"
    else:
        st.session_state.filtered = df.copy()
        st.session_state.filter_desc = "Sin filtro"

st.sidebar.subheader("➕ Insertar nuevo filme")
with st.sidebar.form("new_movie_form", clear_on_submit=True):
    f_title = st.text_input("Título")
    f_director = st.text_input("Director")
    f_year = st.number_input("Año", min_value=1800, max_value=2100, value=2000, step=1)
    f_genre = st.text_input("Género")
    submitted = st.form_submit_button("Insertar")
    if submitted:
        payload = {
            "title": f_title or None,
            "director": f_director or None,
            "year": int(f_year) if f_year else None,
            "genre": f_genre or None,
            "createdAt": firestore.SERVER_TIMESTAMP,
        }
        new_ref = db.collection(COLLECTION).document()
        new_ref.set(payload)
        st.success(f"Filme insertado: {payload.get('title')}")
        st.cache_data.clear()
        df = load_movies_df()

# ---------- Main ----------
st.title("🎬 Movies Dashboard")
if "filtered" not in st.session_state:
    st.session_state.filtered = df.copy()
    st.session_state.filter_desc = "Sin filtro"

if show_all:
    st.header("Todos los filmes")
    st.dataframe(df, use_container_width=True, hide_index=True)

st.subheader(f"Resultado actual: {st.session_state.filter_desc}")
st.write(f"Total encontrados: **{len(st.session_state.filtered)}**")
st.dataframe(st.session_state.filtered, use_container_width=True, hide_index=True)
