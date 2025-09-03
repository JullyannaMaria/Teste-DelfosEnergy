CREATE TABLE data (
    timestamp TIMESTAMP PRIMARY KEY,
    wind_speed FLOAT,
    power FLOAT,
    ambient_temprature FLOAT
);

INSERT INTO data (timestamp, wind_speed, power, ambient_temprature)
SELECT 
    ts,
    random()*20,
    random()*100,
    15 + random()*10
FROM generate_series(
    NOW() - INTERVAL '10 days',
    NOW(),
    INTERVAL '1 minute'
) AS ts;