# Labs

Every lab follows the same loop. Don't skip steps. Steps 3 and 5 are where the
learning happens.

1. **Build:** write the feature the naive way, the way a rushed dev would.
2. **Commit:** `git commit -m "lab4: vulnerable search endpoint"`
3. **Break:** exploit it with `curl` only. Write down the exact request.
4. **Fix:** a separate commit. The commit message names the vuln class and the mechanism.
5. **Prove:** a test in `tests/` that fails on the vulnerable commit and passes on the fix.
6. **Explain:** answer the "say it out loud" questions in 90 seconds or less, recorded.

Your local LLM can help with Flask syntax and boilerplate. It does **not** write
the vulnerable line, the exploit, or the fix. Those three are the interview.

---

## Lab 1: Plumbing and HTTP (no security yet)

**Build** `GET /documents` (list) and `GET /documents/<id>` (fetch content from S3).
No auth. Just make it work.

Things to get comfortable with, because you'll be reading them in code reviews:

```python
# Where request data comes from in Flask. Know all four on sight.
request.args.get("q")        # query string   /search?q=foo
request.form.get("comment")  # form body      (POST, urlencoded)
request.get_json()           # JSON body
request.headers.get("X-Foo") # headers
# and the route itself:      @app.get("/documents/<doc_id>") -> doc_id arg
```

```python
# f-strings: Python fills in the braces BEFORE anything else sees the string.
x = "world"
s = f"hello {x}"     # s is now just the plain string "hello world"
# Whoever receives `s` (a DB, a shell, a browser) can't tell which part was "yours".
```

**Prove:** `curl -s http://$LAB_HOST:5000/documents | python3 -m json.tool` from your tower

**Say it out loud:** walk through every hop of `GET /documents/2`, from TCP to S3 and back.

---

## Lab 2: Authentication (JWT validation)

**Build** a `require_auth` decorator that pulls the Bearer token, validates it,
and stashes the claims on `g`. Use PyJWT and Keycloak's JWKS.

Get a token and *look* at it before you write any code:

```bash
TOKEN=$(./scripts/get-token.sh alice alice-pass)
echo $TOKEN | cut -d. -f2 | base64 -d 2>/dev/null; echo
```

Questions to answer *before* coding. Each one is a check your decorator must do:
- Which claim says who issued it? What value should it be? (Hint: compare
  `OIDC_ISSUER` and `OIDC_JWKS_URL` in `.env`. Why are the hostnames different?)
- Which claim says who the token is *for*? What happens if you skip that check?
- What does `exp` protect against?
- Which algorithms should you accept? What if you just accept whatever the header says?

A decorator skeleton, since decorators tripped you up in review:

```python
from functools import wraps

def require_auth(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        # 1. get the token out of the header  (what if it's missing? malformed?)
        # 2. validate it                      (which checks? see above)
        # 3. g.user = <claims>                (what will later code trust from here?)
        return view(*args, **kwargs)
    return wrapper
```

**Break** (yes, break your own fix): forge tokens and confirm each is rejected.
Edit the payload without re-signing. Sign it with your own key. Use an expired token.
Use `alg: none`. Use a token for a different audience.

**Say it out loud:** "The API gateway validated the JWT, so we're secure." What's wrong with that sentence?

---

## Lab 3: Authorization and tenant isolation (BOLA / IDOR)

**Build** it vulnerable first: `@require_auth` on `/documents/<id>`, and the query
still only filters on `id`.

**Break:** get alice's token and fetch bob's merger plan. Note how easy sequential IDs make it.

**Fix**, then answer:
- Where does the tenant come from: the request, or the token? Why does it matter?
- Alice and carol are both in acme. Should carol see alice's docs? Decide, then enforce it.
- Return 403 or 404 for someone else's document? (There's a real answer. Find it.)

**Prove:** `test_alice_cannot_read_globex_doc`, `test_bob_cannot_list_acme_docs`.

**Stretch:** Postgres row-level security as a second layer. What does it catch that app code doesn't?

---

## Lab 4: SQL injection

**Build** `GET /search?q=` that searches titles with an f-string query.

**Break:** start by just *seeing* what the DB receives:

```python
query = f"SELECT ... WHERE title ILIKE '%{q}%'"
print(query, flush=True)   # watch `docker compose logs -f app`
```

Then make it return globex rows while logged in as alice. Then make it return
something that isn't a document at all (other tables? `version()`?).

**Fix** with parameters, then answer the question you skipped in the mock:
- Would stripping quote characters from `q` be enough? Try to beat your own filter.
- Mechanically, what does the driver send to Postgres in the parameterized version?
  (Turn on `log_statement = 'all'` in Postgres and look.)

---

## Lab 5: Command injection

**Build** `GET /admin/ping?host=` (heads-up: once this is live, anyone on your LAN
can get a shell in the app container. Stop the app when you're not working on it.)
Write it with `subprocess.run(f"ping -c 1 {host}", shell=True)`.
(You'll need `iputils-ping` in the Dockerfile.)

You already understand this one. The point is making the fix *complete*:
- Switch to list arguments. Does `host=-c 999999` still cause a problem? What's that called?
- What should `host` be validated as? (Look at the `ipaddress` module.)

**Say it out loud:** how SQLi and command injection are the same bug. One sentence.

---

## Lab 6: Path traversal

**Build** `GET /logs?file=` with `"/var/log/application/" + file` and `send_file`.
Sample logs already exist in the container.

**Break:** read `/home/appuser/secret.txt`. Then read `/etc/passwd`.
Try it URL-encoded (`%2e%2e%2f`) too. Does Flask decode it before your code sees it?

Reasoning snippet. Run this in a Python shell; don't paste it into the app:

```python
import os
p = "/var/log/application/" + "../../../etc/passwd"
print(p)
print(os.path.realpath(p))   # what the OS will actually open
```

**Fix** two ways: (a) by hand with `realpath` plus a prefix check, (b) with
`send_from_directory`. Then answer: why is `startswith("/var/log/application")`
without a trailing slash still a bug? (Think: `/var/log/application-backup/`.)

---

## Lab 7: XSS, CSRF, SSRF

- **Stored XSS:** `POST /comments` plus `GET /comments`, building HTML with an
  f-string. (This is the mock question you didn't get to.) Make alice's comment
  run JavaScript in carol's browser. Fix with escaping or templates. Then add a CSP header and explain what it adds.
- **CSRF:** only matters if auth is a *cookie*. Add a cookie-session login path
  and show the difference from Bearer tokens.
- **SSRF:** `POST /import {"url": ...}` that fetches a URL and saves it as a
  document. Make it fetch `http://minio:9000/...` or `http://keycloak:8080/...`
  from inside the network. Explain why that's the AWS metadata-service attack.

---

## Lab 8: Presigned URLs

Change `/documents/<id>` to return a presigned MinIO URL instead of the bytes.
Use `get_s3(public=True)` to sign it, or the URL will point at `minio:9000`, which your tower can't resolve.
- Give it 24h expiry. Paste it into a browser on a *different* machine with *no token*. What does that prove?
- What's the right expiry? What else limits the blast radius?

---

## Lab 9: Signed artifacts (supply chain)

Outside the web app. A folder and a terminal are enough.

1. Generate a signing keypair (`openssl` or `cosign generate-key-pair`).
2. Build a tarball of `app/`, sign it.
3. Write a tiny `verify-and-install.sh` that refuses unsigned or modified tarballs.
4. Flip one byte in the tarball. Watch it fail.
5. Answer your own mock question: if the pipeline holds the key, what does
   signing protect against that review alone doesn't? (Hint: look at who can
   write to the artifact store vs. who can call the key.)

---

## Lab 10: Automate it

GitHub Actions on your repo:
- `pytest` against the compose stack (all your regression tests)
- `bandit` (Python SAST): does it catch your Lab 4 and 5 commits if you revert them?
- `semgrep` with a custom rule: flag any `@app.route` without `@require_auth`.
  This is the "500 endpoints, 30 teams" answer from the mock, built for real.

---

## Hooking in the local LLM (later)

Your commit history becomes a labeled dataset: each `labN: vulnerable ...`
commit is a known bug, and each fix commit is the ground truth. Feed your local
model the vulnerable diffs and score what it catches. It's a decent way to
evaluate it as a code reviewer, and it sends your own reviews back through the
same questions.

---

## Lab 11: WAF (ModSecurity + OWASP CRS)

The WAF sits on **:8000** and proxies to the app. The app is *also* still on **:5000**.
That's deliberate (see part F).

Read the audit log while you work:

```bash
tail -f waf/logs/audit.log | jq '{uri: .transaction.request.uri,
  rules: [.transaction.messages[]? | {id: .details.ruleId, msg: .message}]}'
```

(If the log stays empty, run `chmod 777 waf/logs`. nginx in the container isn't root.)

**A. Detection only.** Replay every exploit from Labs 3–8 against :8000, with
the *vulnerable* versions of your code checked out (`git checkout <lab commit>`).
Make a table: exploit | rule IDs that fired | anomaly score | would it block?
At least one of them scores zero. Which one, and why can no WAF ever catch it?

**B. Blocking.** Set `WAF_MODE=On`, then `docker compose up -d waf`. Re-run.
Then run your *pytest suite* through the WAF: `LAB_PORT=8000 pytest`. Do any
legitimate requests break?

**C. False positives.** As alice, post a real comment through the WAF:
`"Let's select the vendors from the shortlist and drop the ones over budget; update the table by Friday."`
If it's blocked, find the rule ID in the log and write the *narrowest* exclusion
you can: one rule, one parameter, one endpoint. Then explain why
`SecRuleRemoveById` in the 999 file is the lazy version.

**D. Paranoia levels.** Re-run A and C at `WAF_PARANOIA=2` and `3`. What do you
gain in detection, and what does it cost in false positives? This trade-off *is*
the job of running a WAF in production.

**E. Virtual patch.** Check out your *vulnerable* Lab 6 code. Write a custom
rule in `REQUEST-900` that blocks traversal on `/logs` only (template in the file).
Then attack your own rule: `%2e%2e%2f`, `..%2f`, `%252e%252e%252f`, `....//`.
Which `t:` transformations close each gap? Why does order matter?

**F. Origin bypass.** Run your blocked SQLi against **:5000** instead. It works.
In AWS, what stops this? (Security groups that allow only the ALB, private
subnets, a secret header from CloudFront checked at the origin.) Fix it here:
take `app` off the host network so only the WAF can reach it, and prove :5000 is
dead from your tower.

**G. (Optional) Ship it.** Point your existing Elastic Agent / Vector setup at
`waf/logs/audit.log`. Build one detection: more than 20 blocked requests from one
IP in 5 minutes.

**Say it out loud:**
- "We have a WAF, so we don't need to fix the SQL injection." Respond.
- When *is* a WAF the right answer? (Name two situations.)
- Map these to AWS WAF: DetectionOnly, CRS, paranoia level, your custom rule, your exclusion.

| Here                    | AWS WAF                               |
|-------------------------|---------------------------------------|
| `DetectionOnly`         | rule action **Count**                 |
| OWASP CRS               | AWS Managed Rules (e.g., Core rule set, SQL database) |
| Anomaly score threshold | label + rule evaluating labels        |
| Your custom `SecRule`   | custom rule in the web ACL            |
| Exclusion               | scope-down statement / rule override |
| (none here)             | rate-based rule (try building one with ModSecurity anyway) |
