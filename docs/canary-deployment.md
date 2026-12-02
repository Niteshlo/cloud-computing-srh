# App Engine Canary Deployment

## Status
Completed

Date: 2026-12-03

## Objective

Test a new App Engine version without immediately sending all production traffic to it.

The existing stable version was:

- Version: `20261202t170733`
- Service: `default`

The new canary version was:

- Version: `canary-v2`
- Service: `default`

## Deployment

The canary version was deployed without promoting it:

```bash
gcloud app deploy app-canary/app.yaml \
  --version=canary-v2 \
  --no-promote
```
The canary version added a `/version` endpoint that returns the running App Engine version and service.

## Testing

Both versions were tested using their direct version URLs.

- The stable version returned HTTP 200 on its health endpoint.
- The canary version returned HTTP 200 on its health endpoint.
- The canary `/version` endpoint returned `canary-v2`.
- The stable version returned HTTP 404 for `/version`, as expected, because that endpoint was added only to the canary.

A random traffic split was configured:

- Stable version: 90%
- Canary version: 10%

Twenty requests to the shared `/version` endpoint produced:

- 18 HTTP 404 responses from the stable version.
- 2 HTTP 200 responses from the canary version.

This matched the expected 90/10 split in this small test. It does not guarantee that every set of 20 requests will produce exactly the same ratio.

Ten requests to the shared health endpoint all returned HTTP 200.

## Final traffic allocation

After testing, traffic was restored to the stable version:

```bash
gcloud app services set-traffic default \
  --splits=20261202t170733=1 \
  --split-by=random
```

Final verified allocation:

- Stable version `20261202t170733`: 100%
- Canary version `canary-v2`: 0%

The canary version remains deployed and can be inspected or tested again.

## Conclusion

The canary deployment was successful. App Engine allowed a second version to be deployed independently, tested directly, and introduced to a small share of production traffic. The traffic split was then safely restored to the stable version.

Canary deployment reduces the risk of releasing a new version to all users at once, but a small test sample does not prove that the new version is free of defects.
