import sys
import httpx
import pandas as pd
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, TIMESTAMP, ForeignKey
from sqlalchemy.orm import declarative_base, Session

# Definição do modelo alvo
Base = declarative_base()

class Signal(Base):
    __tablename__ = "signal"

    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True)

class Data(Base):
    __tablename__ = "data"

    timestamp = Column(TIMESTAMP, primary_key=True)
    signal_id = Column(Integer, ForeignKey("signal.id"), primary_key=True)
    value = Column(Float)

# Conexão com banco alvo
engine = create_engine("postgresql://alvo_user:alvo_pass@db_alvo:5432/alvo_db")
Base.metadata.create_all(engine)

def run_etl(date_str: str):
    start = datetime.fromisoformat(date_str).replace(hour=0, minute=0, second=0)
    end = start.replace(hour=23, minute=59, second=59)

    # Extração
    resp = httpx.get("http://api:8000/data/", params=[
        ("start", start.isoformat()), ("end", end.isoformat()),
        ("variables", "timestamp"),("variables", "wind_speed"), ("variables", "power")
    ])
    df = pd.DataFrame(resp.json()["results"]).set_index("timestamp")
    df.index = pd.to_datetime(df.index)

    # Transformação
    agg = df.resample("10min").agg(["mean", "min", "max", "std"]).reset_index()
    agg.columns = ["timestamp"] + [f"{v}_{s}" for v, s in agg.columns[1:]]

    # Carga

    with Session(engine) as s:
        # Pega todos os sinais existentes
        signals = {sig.name: sig.id for sig in s.query(Signal).all()}

        # Cria sinais novos, caso precise
        new_signals = [Signal(name=name) for name in agg.columns[1:] if name not in signals]
        if new_signals:
            s.add_all(new_signals)
            s.commit()  
            # Atualiza o dicionário com os IDs dos sinais que foram criados no commit acima
            signals.update({sig.name: sig.id for sig in new_signals})

        # Cria todos os objetos Data
        data_objects = []
        for _, row in agg.iterrows():
            timestamp = row["timestamp"]
            for col, val in row.items():
                if col != "timestamp" and pd.notnull(val):
                    data_objects.append(Data(timestamp=timestamp, signal_id=signals[col], value=float(val)))

        # Insere todos de uma vez
        s.add_all(data_objects)
        s.commit()

    print(f"ETL concluído para {date_str}")

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit()
    run_etl(sys.argv[1])
