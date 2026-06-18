CREATE INDEX idx_weather_country_last_updated
ON weather_observations(country, last_updated);

CREATE INDEX idx_wind_safe_to_go_out
ON wind_details(safe_to_go_out);