ALTER TABLE wind_details
    ADD COLUMN safe_to_go_out BOOLEAN NOT NULL DEFAULT FALSE;

UPDATE wind_details
SET safe_to_go_out =
    CASE
        WHEN wind_kph <= 40 AND gust_kph <= 60 THEN TRUE
        ELSE FALSE
    END;