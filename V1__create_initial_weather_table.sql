CREATE TABLE weather_observations (
    id CHAR(36) NOT NULL,

    country VARCHAR(100) NOT NULL,
    location_name VARCHAR(150) NOT NULL,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    timezone VARCHAR(100),

    last_updated TIMESTAMP NOT NULL,
    sunrise TIME,

    temperature_celsius DOUBLE PRECISION,

    wind_mph DOUBLE PRECISION,
    wind_kph DOUBLE PRECISION,
    wind_degree INTEGER,
    wind_direction VARCHAR(3),
    gust_mph DOUBLE PRECISION,
    gust_kph DOUBLE PRECISION,

    CONSTRAINT pk_weather_observations PRIMARY KEY (id),
    CONSTRAINT uq_weather_location_time UNIQUE (country, location_name, last_updated)
);