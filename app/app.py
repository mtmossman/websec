"""Document app — skeleton.

This file gives you plumbing only: config, a DB connection, an S3 client,
and a health check. Every route that touches users or data is yours to write
(see LABS.md). Write the vulnerable version first, commit it, exploit it,
then fix it in a separate commit.
"""
import os

import boto3
import psycopg
import requests
from botocore.config import Config
from flask import Flask, g, jsonify, request
from psycopg.rows import dict_row

app = Flask(__name__)


# --- plumbing ---------------------------------------------------------------

def get_db():
    """One connection per request. Rows come back as dicts: row["title"]."""
    if "db" not in g:
        g.db = psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row)
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def get_s3(public=False):
    """public=True signs URLs for the LAN-reachable endpoint (use it for presigned
    URLs in Lab 8). The default talks to S3 over the internal Docker network."""
    endpoint = os.environ["S3_PUBLIC_ENDPOINT" if public else "S3_ENDPOINT"]
    return boto3.client(
        "s3",
        endpoint_url=endpoint,
        aws_access_key_id=os.environ["S3_ACCESS_KEY"],
        aws_secret_access_key=os.environ["S3_SECRET_KEY"],
        region_name="us-east-1",
        config=Config(s3={"addressing_style": "path"}),
    )


BUCKET = os.environ.get("S3_BUCKET", "documents")


@app.get("/health")
def health():
    """Confirms the app can reach every backing service. Not a security control."""
    status = {}
    try:
        get_db().execute("SELECT 1")
        status["postgres"] = "ok"
    except Exception as e:  # noqa: BLE001 - health check reports, doesn't crash
        status["postgres"] = f"error: {e}"
    try:
        get_s3().head_bucket(Bucket=BUCKET)
        status["s3"] = "ok"
    except Exception as e:  # noqa: BLE001
        status["s3"] = f"error: {e}"
    try:
        r = requests.get(os.environ["OIDC_JWKS_URL"], timeout=3)
        status["keycloak_jwks"] = "ok" if r.ok else f"http {r.status_code}"
    except Exception as e:  # noqa: BLE001
        status["keycloak_jwks"] = f"error: {e}"
    healthy = all(v == "ok" for v in status.values())
    return jsonify(status), (200 if healthy else 503)


@app.get("/documents")
def list_documents():
    tenant_id = request.args.get("tenant_id", "")
    
    # Unsafe sql queries
    # query = "SELECT * from documents where tenant_id = " + "'" + tenant_id + "';" # Only boolean based sql injection works with one - for authentication bypass 
    # query = "select * from documents where tenant_id = '%s'" % tenant_id
    # query = "select * from documents where tenant_id = '{}'".format(tenant_id)
    # query = f"SELECT * from documents where tenant_id = '{tenant_id}'"
    
    cursor = get_db()
    #db = psycopg.connect("postgresql://lab:change-me-pg@postgres:5432/docs")
    rows = cursor.execute(tenant_id).fetchall()
    return (rows)

'''
Trying a few manual methods for sql injection prior to turning to sqlmap.
    - Executing multiple commands in a single query
    - Union based sql injection (extracting data from other tables)
    - Boolean based sql injection: 'curl -G --data-urlencode "tenant_id=' OR '1'='1" http://compute.home.lab:5000/documents | jq'
    - For Database enumeration the user space tables would need to be enumerated:
        1. leveraging pg_tables (PostgreSQL specific) you can see standard user creatd tables: SELECT tablename FROM pg_tables WHERE schemaname = 'public';
        2. Leveraging information_schema to see what columns exist in a table and their data type: select column_name, data_type FROM information_schema.columns where table_name = 'documents';
        3. Identify software version of database: select version();
'''
# --- your code starts here ----------------------------------------------------
#
# Lab 1:  GET /documents               list documents
#         GET /documents/<id>          fetch one document's content from S3
# Lab 2:  a require_auth decorator that validates the Bearer JWT
# Lab 3:  tenant isolation
# Lab 4+: see LABS.md
