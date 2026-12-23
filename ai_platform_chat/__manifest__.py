{
    "name": "AI Platform Chat",
    "version": "18.0.1.0.0",
    "category": "Productivity",
    "summary": "The AI Platform assistant inside Odoo, with a verified sign-in",
    "description": """
AI Platform Chat
================

Puts the AI Platform assistant in the Odoo backend and proves to the platform who is asking.

* Only people who work in the backend, and only the groups you choose. Portal/public users never.
* Adds no scheduled actions and stores nothing about the chat. For each question Odoo answers one
  small request (it signs a pass); the answer itself goes from the platform straight to the browser.
""",
    "author": "Deliverydevs",
    "license": "MIT",
    "depends": ["base", "web"],
    "data": [
        "security/ir.model.access.csv",
        "views/ai_platform_chat_settings_views.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "ai_platform_chat/static/src/js/boot.js",
        ],
    },
    "installable": True,
    "application": False,
}
