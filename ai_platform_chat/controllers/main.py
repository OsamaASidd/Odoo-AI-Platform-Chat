import logging

from odoo import http
from odoo.exceptions import AccessError
from odoo.http import request

from .. import passes

_logger = logging.getLogger(__name__)


class AIPlatformChat(http.Controller):
    @http.route("/ai_platform_chat/boot", type="json", auth="user", methods=["POST"])
    def boot(self):
        """Tells the backend where the chat is, for people who may use it. Never in the way: any
        problem here only means no chat button."""
        try:
            settings = request.env["ai_platform_chat.settings"].sudo().get()
            if settings.may_chat(request.env.user):
                return {
                    "offer": True,
                    "src": f"{settings.platform_url}/w/{settings.site_key}/widget.js",
                    "person": request.env.user.login,
                }
        except Exception:
            _logger.warning("chat not offered", exc_info=True)
        return {"offer": False}

    @http.route("/ai_platform_chat/token", type="json", auth="user", methods=["POST"], csrf=True)
    def token(self):
        """A one-minute, one-use pass for the person signed in here. It takes no arguments: nobody
        can ask for somebody else's."""
        settings = request.env["ai_platform_chat.settings"].sudo().get()
        user = request.env.user
        if not settings.may_chat(user):
            raise AccessError("You may not use the assistant.")
        token = passes.sign(settings.sudo()._get_private_key(), settings.issuer, settings.app, user.login)
        return {"token": token, "expires_in": passes.SECONDS}
