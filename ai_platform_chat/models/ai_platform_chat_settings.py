import re

from odoo import api, fields, models
from odoo.exceptions import AccessError, ValidationError
from odoo.tools.translate import _

from .. import passes

ADDRESS = re.compile(r"^(https://[a-z0-9.-]+(:\d{1,5})?|http://(localhost|127\.0\.0\.1)(:\d{1,5})?)$")
SITE_KEY = re.compile(r"^pk_[A-Za-z0-9_-]{20,60}$")
APP = re.compile(r"^[a-z0-9-]+/[a-z0-9-]+$")


class AIPlatformChatSettings(models.Model):
    """A single, admin-only record: connection details for the AI Platform assistant.

    Mirrors the ERPNext app's "AI Platform Chat Settings" Single doctype. There is always exactly
    one record (id 1); use get() rather than search()/create() directly.
    """

    _name = "ai_platform_chat.settings"
    _description = "AI Platform Chat Settings"

    enabled = fields.Boolean(string="Show the chat")
    allowed_group_ids = fields.Many2many(
        "res.groups",
        string="Only for these roles",
        help="Empty = everyone who works in the backend.",
    )
    platform_url = fields.Char(string="Platform address", help="e.g. https://ai.example.com")
    site_key = fields.Char(string="Site key", help="Starts with pk_ — copied from the portal.")
    app = fields.Char(string="App", help="customer/app — copied from the portal.")
    issuer = fields.Char(string="This site's address")
    public_key = fields.Char(string="Public key", readonly=True, copy=False)
    private_key = fields.Char(
        string="Private key",
        readonly=True,
        copy=False,
        groups="base.group_system",
        help="Stays in this Odoo, never shown. Only System Administrators may even read this field.",
    )

    @api.model
    def get(self):
        """The one settings record, creating it the first time it's needed."""
        record = self.search([], limit=1)
        return record if record else self.create({})

    def _normalize_address(self, value, label):
        value = (value or "").strip().rstrip("/").lower()
        if value and not ADDRESS.match(value):
            raise ValidationError(_("%s: an https address such as https://ai.example.com") % label)
        return value

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            self._apply_normalization(vals)
        records = super().create(vals_list)
        records._check_complete()
        return records

    def write(self, vals):
        self._apply_normalization(vals)
        result = super().write(vals)
        self._check_complete()
        return result

    def _apply_normalization(self, vals):
        if "platform_url" in vals:
            vals["platform_url"] = self._normalize_address(vals["platform_url"], _("Platform address"))
        if "issuer" in vals:
            vals["issuer"] = self._normalize_address(vals["issuer"], _("This site's address"))
        if "site_key" in vals:
            vals["site_key"] = (vals["site_key"] or "").strip()
            if vals["site_key"] and not SITE_KEY.match(vals["site_key"]):
                raise ValidationError(_("The site key starts with pk_ : copy it again from the portal."))
        if "app" in vals:
            vals["app"] = (vals["app"] or "").strip()
            if vals["app"] and not APP.match(vals["app"]):
                raise ValidationError(_("The app looks like customer/app: copy it again from the portal."))

    def _check_complete(self):
        for record in self:
            if record.enabled and not (record.platform_url and record.site_key and record.app and record.public_key):
                raise ValidationError(_("Fill in the three values from the portal and create the keys first."))

    def create_keys(self):
        """A new pair. The private key stays here; only the public one is shown."""
        self.env.user._is_system() or self._raise_system_only()
        for record in self:
            private_key, public_key = passes.new_keys()
            record.write({"private_key": private_key, "public_key": public_key})

    def test_pass(self):
        """For the portal's "Check": names you, works for that check only."""
        self.ensure_one()
        self.env.user._is_system() or self._raise_system_only()
        if not (self.public_key and self.app):
            raise ValidationError(_("Create the keys and fill in the app first."))
        return passes.sign(
            self._get_private_key(), self.issuer, self.app + passes.CHECK_SUFFIX, self.env.user.login
        )

    def _get_private_key(self):
        self.ensure_one()
        return self.sudo().private_key

    def _raise_system_only(self):
        raise AccessError(_("Only Settings administrators may do this."))

    def may_chat(self, user):
        """Staff only: a person signed in to the backend, with one of the chosen roles (none = all).
        Portal/public users never."""
        if not self.enabled or not user or user._is_public():
            return False
        if not user.has_group("base.group_user"):
            return False
        allowed = self.allowed_group_ids
        return not allowed or bool(set(allowed.ids) & set(user.groups_id.ids))
