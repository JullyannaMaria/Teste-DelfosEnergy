# Teste ETL - Delfos Energy

## Passos para rodar

1. Subir containers:
   docker-compose up --build -d

2. API disponível em:
   http://localhost:8000/data/?start={data_inicio}&end={data_fim}&variables=timestamp&variables=wind_speed&variables=power

   Exemplo de data_inicio: 2025-08-24T00:00:00
   Exemplo de data_fim: 2025-09-03T23:59:59

3. Rodar ETL:

   docker-compose run --rm --build etl python etl.py {data_inicio} {data_fim}

   EXEMPLO:  docker-compose run --rm --build etl python etl.py 2025-08-24T00:00:00 2025-09-03T23:59:59
