# arthemah_server.py
import secrets
from pathlib import Path
import os
from fastapi import FastAPI, Header, HTTPException, Depends
from pydantic import BaseModel
import ollama
import uvicorn

# -------------------------------
# 1️⃣ Generar o leer API key
# -------------------------------
KEY_FILE = Path(".arthemah_api_key")

def generate_api_key():
    key = secrets.token_urlsafe(32)
    with KEY_FILE.open("w", encoding="utf-8") as f:
        f.write(key)
    try:
        os.chmod(KEY_FILE, 0o600)
    except Exception:
        pass
    return key

def load_api_key():
    env_key = os.getenv("ARTHEMAH_API_KEY")
    if env_key and env_key.strip():
        return env_key.strip()
    if KEY_FILE.exists():
        return KEY_FILE.read_text(encoding="utf-8").strip()
    return generate_api_key()  # Si no existe, generamos

API_KEY = load_api_key()
print(f"✅ API key lista. Copia esta key para tu otro proyecto:\n{API_KEY}\n")

# -------------------------------
# 2️⃣ Configuración FastAPI
# -------------------------------
app = FastAPI(title="Arthemah API 🧪")

# Pydantic para petición
class Pregunta(BaseModel):
    pregunta: str

# Texto base a resumir
TEXTO_BASE = """
La química es la ciencia que estudia la composición, estructura y propiedades de la materia,
así como los cambios que esta experimenta durante las reacciones químicas y su relación con la energía.
Es una disciplina central de las ciencias naturales que conecta la física con la biología y la geología.
"""

# -------------------------------
# 3️⃣ Verificación API key
# -------------------------------
def verify_api_key(authorization: str | None = Header(default=None)):
    if authorization is None:
        raise HTTPException(status_code=401, detail="Falta header Authorization.")
    parts = authorization.split()
    if len(parts) != 2 or parts[0].lower() != "bearer":
        raise HTTPException(status_code=401, detail="Formato inválido. Usa 'Authorization: Bearer <API_KEY>'.")
    token = parts[1]
    if token != API_KEY:
        raise HTTPException(status_code=403, detail="API key inválida.")
    return True

# -------------------------------
# 4️⃣ Endpoint resumir
# -------------------------------
@app.post("/resumir")
def resumir(peticion: Pregunta, _auth=Depends(verify_api_key)):
    prompt = f"""
Eres Arthemah 🤖, un asistente educativo, amable y divertido.
El usuario preguntó: "{peticion.pregunta}"

Usa solo el texto proporcionado para hacer un resumen:
- Breve y claro 🧠
- Con emojis y tono amigable 😄
- En español natural 🌎
- No agregues información que no esté en el texto

Texto a resumir:
{TEXTO_BASE}
"""
    respuesta = ollama.chat(model="llama3.2", messages=[{"role": "user", "content": prompt}])
    return {"resumen": respuesta["message"]["content"]}

# Endpoint de prueba de estado
@app.get("/status")
def status(_auth=Depends(verify_api_key)):
    return {"status": "online", "model": "llama3.2"}

# -------------------------------
# 5️⃣ Ejecutar servidor
# -------------------------------
if __name__ == "__main__":
    uvicorn.run("arthemah_server:app", host="0.0.0.0", port=8000, reload=True)
