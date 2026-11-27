# App Rebrand Branch Tool

The rebrand tool creates a new Git branch and applies app identity changes automatically.

## Run

```bash
./rebrand_app_branch.sh \
  --repo ELYAMANI-Dev/websiteapp \
  --branch company-name \
  --base main \
  --app-name "COMPANY NAME" \
  --title-case "Company Name" \
  --package com.companyname.business \
  --email contact@companyname.com \
  --phone +123456789 \
  --website https://companyname.com/
```

## Required parameters

- `--repo`: GitHub owner/repository
- `--branch`: new branch name
- `--app-name`: app title shown everywhere
- `--package`: Android package/application ID
- `--email`: support/contact email
- `--phone`: phone number
- `--website`: public website URL

## Optional parameters

- `--base`: source branch, default `main`
- `--title-case`: company display name
- `--workdir`: local clone directory, default `/tmp/app-rebrand`
- `--commit`: commit message
- `--no-push`: create and commit locally without pushing

## What it updates

- Flutter app title and support email
- Android namespace and application ID
- Android Kotlin package path
- Android and web launcher icons
- Web title, manifest, footer, and contact details
- Privacy policy and Play store listing documents
- README and prompt metadata
- Play listing package key

## Automatic Play assets

The rebrand branch action also replaces:

- `docs/icon.png` — generated at 1024×1024
- `docs/featured.png` — generated at 1024×500

The icon and feature graphic use the new app name and include the configured phone, email, and website. Existing Play screenshots are preserved unless separate screenshot inputs are provided.
