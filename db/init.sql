-- Two tenants, sequential IDs on purpose (Lab 3 is about why that matters).

CREATE TABLE tenants (
    id    TEXT PRIMARY KEY,          -- matches the Keycloak group name
    name  TEXT NOT NULL
);

CREATE TABLE documents (
    id           SERIAL PRIMARY KEY,
    tenant_id    TEXT NOT NULL REFERENCES tenants(id),
    owner        TEXT NOT NULL,      -- Keycloak preferred_username
    title        TEXT NOT NULL,
    storage_key  TEXT NOT NULL,      -- object key in the S3 bucket
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE comments (
    id          SERIAL PRIMARY KEY,
    tenant_id   TEXT NOT NULL REFERENCES tenants(id),
    author      TEXT NOT NULL,
    content     TEXT NOT NULL,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);

INSERT INTO tenants (id, name) VALUES
    ('acme',   'Acme Corp'),
    ('globex', 'Globex Corporation');

INSERT INTO documents (tenant_id, owner, title, storage_key) VALUES
    ('acme',   'alice', 'Q3 financial summary',  'acme/q3-summary.txt'),
    ('acme',   'alice', 'Vendor contract draft', 'acme/vendor-contract.txt'),
    ('globex', 'bob',   'Merger plan (CONFIDENTIAL)', 'globex/merger-plan.txt'),
    ('globex', 'bob',   'Board minutes',         'globex/board-minutes.txt');

INSERT INTO comments (tenant_id, author, content) VALUES
    ('acme', 'alice', 'Reminder: Q3 numbers due Friday.');
