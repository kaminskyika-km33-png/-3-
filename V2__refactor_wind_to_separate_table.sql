CREATE TABLE wind_details (
    id CHAR(36) NOT NULL,
    weather_observation_id CHAR(36) NOT NULL,

    wind_mph DOUBLE PRECISION,
    wind_kph DOUBLE PRECISION,
    wind_degree INTEGER,
    wind_direction VARCHAR(3),
    gust_mph DOUBLE PRECISION,
    gust_kph DOUBLE PRECISION,

    CONSTRAINT pk_wind_details PRIMARY KEY (id),
    CONSTRAINT uq_wind_weather_observation UNIQUE (weather_observation_id),
    CONSTRAINT fk_wind_weather_observation
        FOREIGN KEY (weather_observation_id)
        REFERENCES weather_observations(id)
        ON DELETE CASCADE
);

INSERT INTO wind_details (
    id,
    weather_observation_id,
    wind_mph,
    wind_kph,
    wind_degree,
    wind_direction,
    gust_mph,
    gust_kph
)
SELECT
    id,
    id,
    wind_mph,
    wind_kph,
    wind_degree,
    wind_direction,
    gust_mph,
    gust_kph
FROM weather_observations;

ALTER TABLE weather_observations
    DROP COLUMN wind_mph,
    DROP COLUMN wind_kph,
    DROP COLUMN wind_degree,
    DROP COLUMN wind_direction,
    DROP COLUMN gust_mph,
    DROP COLUMN gust_kph;