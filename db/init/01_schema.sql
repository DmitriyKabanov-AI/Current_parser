CREATE TABLE IF NOT EXISTS currency_history (
    rate_date date NOT NULL,
    charcode text NOT NULL CHECK (charcode ~ '^[A-Z]{3}$'),
    nominal integer NOT NULL CHECK (nominal > 0),
    value_rub numeric NOT NULL CHECK (value_rub > 0),
    previous_rub numeric CHECK (previous_rub > 0),
    loaded_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (rate_date, charcode)
);

CREATE OR REPLACE VIEW currency_changes AS
SELECT rate_date, charcode, nominal, value_rub, previous_rub,
       value_rub / nominal AS rub_per_unit,
       (value_rub - previous_rub) / nominal AS delta_rub,
       (value_rub - previous_rub) * 100 / NULLIF(previous_rub, 0) AS delta_pct
FROM currency_history;
