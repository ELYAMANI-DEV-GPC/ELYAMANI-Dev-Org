#!/usr/bin/env python3
"""Create or update a Git branch with complete app branding.

Example:
  python3 rebrand_app_branch.py \
    --repo ELYAMANI-Dev/websiteapp \
    --branch example-company \
    --app-name "EXAMPLE COMPANY" \
    --package com.examplecompany.business \
    --email contact@examplecompany.com \
    --phone +123456789 \
    --website https://examplecompany.com/
"""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path


def run(command, cwd=None, check=True):
    result = subprocess.run(command, cwd=cwd, text=True, capture_output=True)
    if check and result.returncode:
        raise RuntimeError((result.stderr or result.stdout).strip())
    return result


def slugify(value):
    import re
    return re.sub(r"[^a-zA-Z0-9]+", "_", value.lower()).strip("_")


def package_slug(package):
    import re
    return re.sub(r"[^a-zA-Z0-9]+", "", package.split(".")[-1].lower())


def write_text(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def replace_known_branding(root, app_name, title_case, slug, email, phone, website, package):
    old_app_names = [
        "BESNARD CHRISTIAN", "TECHMONKEY", "EXTRA NOUVELLE", "CHRONO COMPANY",
        "OTMATRANS", "RAKMAJA SURF SCHOOL", "KHADAMNOURI", "PSYCHO-ART CENTER",
    ]
    old_slugs = [
        "besnard_christian", "besnardchristian", "techmonkey", "extra_nouvelle",
        "extranouvelle", "chrono_company", "chronocompany", "otmatrans",
        "rakmajasurfschool", "khadamnouri", "psycho_art_center", "psychoartcenter",
    ]
    old_emails = [
        "support@besnardchristian.app", "contact@techmonkey.site",
        "contact@extranouvelle.site", "contact@chronocompany.site",
        "contact@otmatrans.site", "contact@rakmajasurfschool.site",
        "rmoulelkhail@gmail.com", "transmoulelkhail@gmail.com",
    ]

    allowed = {".dart", ".html", ".json", ".txt", ".xml", ".kt", ".kts", ".yaml", ".yml", ".md", ".gradle", ".csv"}
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in allowed:
            continue
        if any(part in {".git", "build", ".dart_tool"} for part in path.parts):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except Exception:
            continue
        original = text
        for old in old_app_names:
            text = text.replace(old, app_name)
        for old in old_slugs:
            text = text.replace(old, slug)
        for old in old_emails:
            text = text.replace(old, email)
        text = text.replace("support@" + slug + ".app", email)

        import re
        text = re.sub(r"com\.([a-zA-Z0-9]+\.)*(?:besnardchristian|techmonkey|extranouvelle|chronocompany|otmatrans|rakmajasurfschool|khadamnouri|psychoartcenter)(?:\.[a-zA-Z]+)*", package, text)
        if text != original:
            write_text(path, text)

    pubspec = root / "pubspec.yaml"
    if pubspec.exists():
        text = pubspec.read_text(encoding="utf-8")
        lines = text.splitlines()
        if lines:
            lines[0] = "name: " + slug
        pubspec.write_text("\n".join(lines) + ("\n" if text.endswith("\n") else ""), encoding="utf-8")


def update_android(root, app_name, package):
    gradle = root / "android/app/build.gradle.kts"
    if not gradle.exists():
        gradle = root / "android/app/build.gradle"
    if gradle.exists():
        text = gradle.read_text(encoding="utf-8")
        import re
        text = re.sub(r'namespace\s*=\s*"[^"]+"', f'namespace = "{package}"', text)
        text = re.sub(r'applicationId\s*=\s*"[^"]+"', f'applicationId = "{package}"', text)
        text = re.sub(r'applicationId\s*(?:=\s*)?["][^"]+["]', f'applicationId = "{package}"', text)
        gradle.write_text(text, encoding="utf-8")

    manifest = root / "android/app/src/main/AndroidManifest.xml"
    if manifest.exists():
        text = manifest.read_text(encoding="utf-8")
        text = text.replace(text[text.find('android:label="') + 15:text.find('android:label="') + 15 + text[text.find('android:label="') + 15:].find('"')], app_name) if 'android:label="' in text else text
        import re
        text = re.sub(r'android:label="[^"]*"', f'android:label="{app_name}"', text)
        manifest.write_text(text, encoding="utf-8")

    main_activity = next((root / "android/app/src/main/kotlin").rglob("MainActivity.kt"), None)
    if main_activity:
        if main_activity.read_text(encoding="utf-8").startswith("package "):
            text = main_activity.read_text(encoding="utf-8")
            import re
            text = re.sub(r'^package\s+[\w.]+', f'package {package}', text, count=1)
            main_activity.write_text(text, encoding="utf-8")

        desired = root / "android/app/src/main/kotlin" / Path(*package.split(".")) / "MainActivity.kt"
        if main_activity != desired:
            desired.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(main_activity), str(desired))
            main_activity = desired

    # Remove empty old Kotlin directories.
    kotlin_root = root / "android/app/src/main/kotlin"
    if kotlin_root.exists():
        for directory in sorted((p for p in kotlin_root.rglob("*") if p.is_dir()), reverse=True):
            try:
                directory.rmdir()
            except OSError:
                pass


def update_metadata(root, app_name, title_case, email, phone, website, package):
    privacy = root / "docs/privacy.txt"
    write_text(privacy, f"""Privacy Policy for {app_name}

Effective date: 2026-01-01

{app_name} is provided by {title_case}. This policy explains how the mobile app handles information.

Information handled by the app
The app allows users to save operational records, task notes, work progress, project follow-up entries, and local business preferences. This information is stored on the device using local app storage.

No account or cloud sync
{app_name} does not require account registration. It does not upload operation records to a server, provide cloud sync, or sell personal information.

Data collection
The app does not collect analytics, advertising identifiers, precise location, contacts, photos, microphone input, payment information, or health data.

Data sharing
The app does not share user records or preferences with {title_case} or third parties.

Data retention and deletion
Records remain on the device until app data is deleted or the app is uninstalled.

Children
The app is a general productivity and operations tool and is not directed to children under 13.

Contact
{title_case}
{email}
Phone: {phone}
Website: {website}
""")

    store = root / "docs/store_listing.txt"
    write_text(store, f"""App name
{app_name}

Short description
Manage operations, projects, and daily business workflows from one place.

Full description
{app_name} helps teams track operational work with clarity and speed. The app combines daily task management, operational record tracking, progress monitoring, and a business-ready dashboard in one focused mobile workflow.

Create local records, assign responsibility, monitor due work, update progress, and review performance from a simple, modern overview.

Category
Business

Website
{website}

Contact
{email}
{phone}
""")

    listing = root / "docs/play_listing_defaults.json"
    listing.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "schema_version": 1,
        "applications": {
            package: {
                "title": app_name,
                "short_description": "Manage operations, projects, and daily business workflows from one place.",
                "full_description": f"{app_name} helps teams track operational work with clarity and speed. Create local records, assign responsibility, monitor due work, update progress, and review performance from a modern dashboard.",
                "source_screenshots": ["docs/screens/1.png", "docs/screens/2.png", "docs/screens/3.png"],
                "generated_from": f"{title_case} product documentation and store listing metadata",
                "generated_at": "2026-01-01T00:00:00.000000+00:00",
            }
        },
    }
    listing.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    readme = root / "README.md"
    write_text(readme, f"""# {app_name} Business Manager

{app_name} is a local-first operations management app.

## Contact

- Company: {title_case}
- Email: {email}
- Phone: {phone}
- Website: {website}

## Android package

`{package}`
""")

    prompt = root / "prompt.txt"
    write_text(prompt, f"""using $gpc-app-builder create this app
app title: {app_name}
company name: {title_case}
email address: {email}
phone: {phone}
website: {website}
""")


def generate_assets(root, app_name, email, phone, website):
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        print("Pillow unavailable; skipped icon generation", file=sys.stderr)
        return

    def font(size, bold=False):
        candidates = [
            "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
            "/Library/Fonts/Arial Bold.ttf",
            "/System/Library/Fonts/Helvetica.ttc",
        ] if bold else ["/System/Library/Fonts/Helvetica.ttc"]
        for candidate in candidates:
            try:
                return ImageFont.truetype(candidate, size)
            except Exception:
                pass
        return ImageFont.load_default()

    navy, blue, cyan, gold, white = (8, 27, 48, 255), (28, 111, 176, 255), (32, 190, 214, 255), (237, 180, 63, 255), (255, 255, 255, 255)
    icon = Image.new("RGBA", (1024, 1024), navy)
    d = ImageDraw.Draw(icon)
    d.rounded_rectangle((155, 155, 869, 869), radius=180, fill=white, outline=cyan, width=28)
    f = font(72, True)
    bbox = d.textbbox((0, 0), app_name, font=f)
    d.text(((1024 - (bbox[2] - bbox[0])) / 2, 430), app_name, font=f, fill=navy)

    featured = Image.new("RGBA", (1024, 500), navy)
    d = ImageDraw.Draw(featured)
    d.rounded_rectangle((55, 55, 969, 445), radius=34, fill=(255, 255, 255, 12), outline=cyan, width=4)
    f = font(58, True)
    bbox = d.textbbox((0, 0), app_name, font=f)
    d.text(((1024 - (bbox[2] - bbox[0])) / 2, 120), app_name, font=f, fill=white)
    d.text((130, 225), "Local operations and business manager", font=font(26, True), fill=(205, 234, 246, 255))
    d.text((130, 295), phone + "  |  " + email, font=font(26, True), fill=cyan)
    d.text((130, 345), website.removeprefix("https://").removeprefix("http://"), font=font(26, True), fill=gold)

    docs = root / "docs"
    docs.mkdir(parents=True, exist_ok=True)
    icon.save(docs / "icon.png")
    featured.convert("RGB").save(docs / "featured.png")

    web = root / "web"
    (web / "icons").mkdir(parents=True, exist_ok=True)
    featured.convert("RGB").save(web / "featured.png")
    icon.resize((64, 64), Image.Resampling.LANCZOS).save(web / "favicon.png")
    for filename, size in [("Icon-192.png", 192), ("Icon-512.png", 512), ("Icon-maskable-192.png", 192), ("Icon-maskable-512.png", 512)]:
        icon.resize((size, size), Image.Resampling.LANCZOS).save(web / "icons" / filename)


def update_web_footer(root, app_name, email, phone, website):
    index = root / "web/index.html"
    if not index.exists():
        return
    text = index.read_text(encoding="utf-8")
    text = text.replace(
        text[text.rfind("  <footer>"):text.find("</footer>") if text.find("</footer>") >= 0 else len(text)],
        "  <footer>\n"
        f"    {app_name} · {phone} · "
        f"<a href=\"mailto:{email}\">{email}</a> · "
        f"<a href=\"{website}\">{website.removeprefix('https://').removeprefix('http://').rstrip('/')}</a>\n",
    ) if "<footer>" in text else text
    index.write_text(text, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Create a rebranded app branch in a GitHub repository.")
    parser.add_argument("--repo", required=True, help="owner/repository")
    parser.add_argument("--branch", required=True, help="new branch name")
    parser.add_argument("--base", default="main", help="base branch")
    parser.add_argument("--app-name", required=True, help="uppercase app title")
    parser.add_argument("--package", required=True, help="Android applicationId")
    parser.add_argument("--email", required=True)
    parser.add_argument("--phone", required=True)
    parser.add_argument("--website", required=True)
    parser.add_argument("--title-case", help="company name; defaults to app name title-cased")
    parser.add_argument("--workdir", default="/tmp/app-rebrand")
    parser.add_argument("--commit", default="Apply app rebrand")
    parser.add_argument("--no-push", action="store_true")
    args = parser.parse_args()

    title_case = args.title_case or args.app_name.title()
    slug = slugify(args.app_name)
    workdir = Path(args.workdir)
    if workdir.exists():
        shutil.rmtree(workdir)

    run(["gh", "repo", "clone", args.repo, str(workdir)])
    run(["git", "fetch", "origin"], cwd=workdir)
    run(["git", "switch", "-c", args.branch, "origin/" + args.base], cwd=workdir)

    replace_known_branding(workdir, args.app_name, title_case, slug, args.email, args.phone, args.website, args.package)
    update_android(workdir, args.app_name, args.package)
    update_metadata(workdir, args.app_name, title_case, args.email, args.phone, args.website, args.package)
    generate_assets(workdir, args.app_name, args.email, args.phone, args.website)
    update_web_footer(workdir, args.app_name, args.email, args.phone, args.website)

    if (workdir / "lib/main.dart").exists():
        text = (workdir / "lib/main.dart").read_text(encoding="utf-8")
        text = text.replace("const String appName = 'BESNARD CHRISTIAN';", f"const String appName = '{args.app_name}';")
        text = text.replace("const String supportEmail = 'support@besnardchristian.app';", f"const String supportEmail = '{args.email}';")
        write_text(workdir / "lib/main.dart", text)

    run(["git", "add", "-A"], cwd=workdir)
    status = run(["git", "status", "--short"], cwd=workdir).stdout.strip()
    if not status:
        print("No changes to commit.")
        return
    run(["git", "-c", "user.name=ELYAMANI MOULELKHAIL", "-c", "user.email=elyamani@users.noreply.github.com", "commit", "-m", args.commit], cwd=workdir)
    if not args.no_push:
        run(["git", "push", "-u", "origin", args.branch], cwd=workdir)
        print(f"Created and pushed branch {args.branch}: https://github.com/{args.repo}/tree/{args.branch}")
    else:
        print(f"Created branch {args.branch} locally at {workdir}")


if __name__ == "__main__":
    main()
