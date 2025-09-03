import os
from datetime import datetime
from typing import List
import psycopg2
from fastapi import FastAPI, Query

app = FastAPI()

def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "db_fonte"),
        port=os.getenv("DB_PORT", "5432"),
        database="fonte_db",
        user="fonte_user",
        password="fonte_pass"
    )

@app.get("/data/")
def get_data(start: str, end: str, variables: List[str] = Query(...)):
    allowed_variables = ['timestamp', 'wind_speed', 'power', 'ambient_temprature']
    selected_vars = [v for v in ['timestamp'] + variables if v in allowed_variables]

    if not selected_vars:
        return {"error": "Nenhuma variável válida fornecida."}

    try:
        start_dt = datetime.fromisoformat(start)
        end_dt = datetime.fromisoformat(end)
    except ValueError:
        return {"error": "Formato de data incorreto. Usar dessa forma -> YYYY-MM-DDTHH:MM:SS."}

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                f"SELECT {', '.join(selected_vars)} FROM data WHERE timestamp BETWEEN %s AND %s",
                (start_dt, end_dt)
            )
            rows = cur.fetchall()

    # aqui retorna a lista de dicionários com os nomes das colunas
    results = [dict(zip(selected_vars, row)) for row in rows]
    return {"results": results}
