CREATE TABLE companies (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    industry VARCHAR(100) NOT NULL,
    city VARCHAR(100) NOT NULL,
    employees INTEGER NOT NULL
);

INSERT INTO companies (name, industry, city, employees)
VALUES
    ('Ural Analytics', 'Analytics', 'Chelyabinsk', 140),
    ('Siberian Retail', 'Retail', 'Novosibirsk', 320),
    ('Volga Data Systems', 'IT', 'Kazan', 230),
    ('Northern Logistics', 'Logistics', 'Yekaterinburg', 175),
    ('Kama Finance Group', 'Finance', 'Perm', 410);
