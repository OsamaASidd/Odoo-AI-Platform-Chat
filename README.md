# AI Platform Chat (Odoo app)

Puts the AI Platform assistant in the Odoo backend and proves to the platform who is asking.

- For Odoo **17.0** and **18.0**. Needs nothing besides Odoo and the `cryptography` Python package
  (already a dependency of Odoo itself).
- Only people who work in the backend, and only the groups you choose. Portal and public users never.
- Adds no scheduled actions and stores nothing about the chat. For each question Odoo answers one
  small request (it signs a pass); the answer itself goes from the platform straight to the browser.

## Install

Copy (or clone) `ai_platform_chat/` into one of the server's addons paths, then:

```bash
./odoo-bin -d <your database> -i ai_platform_chat
```

Or from the Apps menu: **Apps → Update Apps List**, remove the default "Apps" filter, search
**AI Platform Chat**, **Activate**.

### Odoo in Docker containers

Bind-mount this repository's `ai_platform_chat/` folder into the image's extra-addons path, e.g.
with the official `odoo` image:

```yaml
services:
  odoo:
    image: odoo:18.0
    volumes:
      - ./Odoo-AI-Platform-Chat/ai_platform_chat:/mnt/extra-addons/ai_platform_chat
```

Then install it the same way (`-i ai_platform_chat` on first boot, or via Apps once running).

**Updates:** pull the new version of this repository into the same addons path, then
`./odoo-bin -d <your database> -u ai_platform_chat` (or **Apps → Upgrade** from the UI). Settings
and keys are kept across upgrades.

## Set up (about five minutes)

Have two tabs open: Odoo (**Settings → AI Platform Chat**, as a System Administrator) and the
platform's portal (**Apps → your app → Verified sign-in**).

1. Portal → Odoo: copy **Platform address**, **Site key** and **App**.
2. Odoo: **Create keys**. The private key stays in this Odoo and is never shown.
3. Odoo → portal: copy **This site's address** and **Public key**, then save in the portal.
4. Odoo: **Make a test pass**, paste it in the portal and press **Check** (within one minute).
   The portal shows the person it names: you.
5. Odoo: choose the roles (empty = everyone in the backend), tick **Show the chat**, save and
   reload the page.

## What a pass holds

The person's Odoo login, this site's address, the platform app, a random number, and the time it
was made. No password, no role, no business data. It is valid for 60 seconds and for one question.

## Good to know

- **New keys:** "Create new keys" stops the chat until the new public key is saved in the portal.
- **Someone leaves:** deactivate the user in Odoo. Without a session there are no more passes.
- **Server clock:** must be right to within 30 seconds (NTP), otherwise passes are refused.
- **A strict Content-Security-Policy** on your proxy must allow the platform's address for
  `script-src`, `connect-src` and `img-src`.
- **Hide the chat for a while:** untick **Show the chat** here, or switch the app off in the
  platform's portal (Apps → Switch off). Either way the button is gone after a page reload and
  nothing else changes.
- **Private key storage:** Odoo has no built-in encrypted-at-rest field type (unlike Frappe's
  `Password` fieldtype, which the ERPNext sibling app relies on). The `private_key` field is
  restricted to the **Settings** access group at the field level and never rendered in any view.
  Treat database backups accordingly.
- **Remove it:** uninstall from **Apps**, or `./odoo-bin -d <your database> -u base` after
  removing the module from the addons path.

## Relationship to the ERPNext app

This is the Odoo twin of
[`ERPNext-AI-Platform-Chat`](https://github.com/Deliverydevs-ME/ERPNext-AI-Platform-Chat) — same
platform, same signed-pass mechanism (`passes.py` is byte-for-byte identical between the two
repos), same five-minute setup flow. Only the host-framework glue differs (Odoo controllers/ORM
model here, Frappe hooks/doctype there).

Licence: MIT.
