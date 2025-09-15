import os, json, pandas as pd
import firebase_admin
from firebase_admin import credentials, firestore

def init_firebase():
    # 1) Intentar desde secrets en Streamlit Cloud
    json_blob = os.environ.get("FIREBASE_SERVICE_ACCOUNT_JSON", None)
    if json_blob and json_blob.strip().startswith("{"):
        cred = credentials.Certificate(json.loads(json_blob))
    else:
        # 2) Local: variable de entorno con ruta
        path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS", None)
        if not path or not os.path.exists(path):
            raise RuntimeError("Configura FIREBASE_SERVICE_ACCOUNT_JSON o GOOGLE_APPLICATION_CREDENTIALS")
        cred = credentials.Certificate(path)
    if not firebase_admin._apps:
        firebase_admin.initialize_app(cred)
    return firestore.client()

def migrate_csv(csv_path, collection="movies", batch_size=400):
    db = init_firebase()
    df = pd.read_csv(csv_path)
    batch = db.batch()
    count = 0
    for i, row in df.iterrows():
        doc_ref = db.collection(collection).document(str(i))
        payload = {k: (None if pd.isna(v) else v) for k, v in row.to_dict().items()}
        batch.set(doc_ref, payload)
        count += 1
        if count % batch_size == 0:
            batch.commit()
            batch = db.batch()
            print(f"Subidos {count} documentos...")
    if count % batch_size != 0:
        batch.commit()
    print(f"Migración completa. Total insertados: {count}")

if __name__ == "__main__":
    # Cambia la ruta al CSV si es necesario
    migrate_csv("movies.csv")
