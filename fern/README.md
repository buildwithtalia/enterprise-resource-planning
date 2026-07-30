# Fern configuration

This directory contains the [Fern](https://buildwithfern.com) setup used to
generate the Enterprise Resource Planning API's SDKs and developer
documentation from a single source of truth.

## Layout

```
fern/
├── fern.config.json     # Organization + Fern CLI version
├── generators.yml       # SDK generator groups (TypeScript, Python)
├── docs.yml             # Developer documentation site config
├── openapi/
│   ├── openapi.yml       # OpenAPI 3.0 definition (source of truth)
│   └── overrides.yml     # SDK ergonomics overrides merged onto the spec
├── pages/               # Handwritten documentation (MDX)
└── assets/              # Docs assets (favicon, images)
```

The OpenAPI definition is kept in sync with
`../postman/specifications/Enterprise Resource Planning API v2.openapi.yaml`.

## Common commands

Install the CLI on demand with `npx`, or globally with `npm i -g fern-api`.

| Task | Command |
| --- | --- |
| Validate config, spec, and docs | `fern check` |
| Generate the TypeScript SDK | `fern generate --group ts` |
| Generate the Python SDK | `fern generate --group python` |
| Preview the docs locally | `fern docs dev` |
| Publish the docs | `fern generate --docs` |

## Generated output

SDKs are written to (relative to the repository root):

- `sdks/typescript` — `@buildwithtalia/erp`
- `sdks/python` — `buildwithtalia-erp`

Regenerate the SDKs whenever `openapi/openapi.yml` changes so the clients stay
in lockstep with the API.
