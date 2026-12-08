# appsec-lab

A deliberately vulnerable multi-tenant document service, built and then fixed
one vulnerability class at a time. Each lab is a vulnerable commit, an
exploit, a fix commit and a regression test.

> ⚠️ Intentionally insecure code with synthetic data. It's exposed on the home LAN
> for learning and gets torn down afterward. Don't put it on the internet.

## Stack

| Service    | Purpose                              | Host URL                  |
|------------|--------------------------------------|---------------------------|
| waf        | ModSecurity + OWASP CRS → app        | http://LAB_HOST:8000      |
| app        | Flask API (you write this), direct   | http://LAB_HOST:5000      |
| keycloak   | OIDC identity provider, realm `lab`  | http://LAB_HOST:8080      |
| postgres   | Document metadata                    | LAB_HOST:5432             |
| s3         | S3-compatible storage (RustFS)       | http://LAB_HOST:9001 (console) |

Tenants: `acme` (alice, carol) and `globex` (bob). Passwords are `<name>-pass`.

## Start

```bash
cp .env.example .env        # set LAB_HOST to this server's LAN IP, change passwords
docker compose up -d --build
docker compose ps           # storage-seed should show "exited (0)"
curl -s http://$LAB_HOST:5000/health   # from your tower
```

LAB_HOST must match what you type in the browser exactly (IP vs. hostname),
or the Keycloak login redirect and JWT issuer checks break. If you change it, run
`docker compose down -v` first: Keycloak only imports the realm on first boot.

Keycloak takes about 30s on first boot. If `/health` shows `keycloak_jwks` failing, wait and retry.

Tear down (wipes the DB and buckets):

```bash
docker compose down -v
```

## Labs

See [LABS.md](LABS.md). Progress:

- [ ] 1 Plumbing  - [ ] 2 AuthN/JWT  - [ ] 3 BOLA  - [ ] 4 SQLi  - [ ] 5 Cmd injection
- [ ] 6 Path traversal  - [ ] 7 XSS/CSRF/SSRF  - [ ] 8 Presigned URLs
- [ ] 9 Artifact signing  - [ ] 10 CI enforcement  - [ ] 11 WAF
