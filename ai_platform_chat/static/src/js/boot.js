/* Adds the AI Platform chat to the Odoo backend. The widget comes from the platform; it asks
 * this site for a pass (/ai_platform_chat/token) when the person starts typing a question.
 *
 * Plain JS, no build step and no framework dependency on purpose — mirrors the ERPNext app's
 * public/js/ai_platform_chat.js, which takes the same approach for the same reason: this file
 * must keep working across Odoo versions without being tied to the web client's internal JS
 * module system.
 */
(function () {
	function jsonRpc(route, params) {
		var csrf = window.odoo && window.odoo.csrf_token;
		var body = {
			jsonrpc: "2.0",
			method: "call",
			params: Object.assign({}, params, csrf ? { csrf_token: csrf } : {}),
		};
		return fetch(route, {
			method: "POST",
			headers: { "Content-Type": "application/json" },
			credentials: "same-origin",
			body: JSON.stringify(body),
		})
			.then(function (r) {
				return r.json();
			})
			.then(function (r) {
				if (r.error) throw new Error(r.error.data && r.error.data.message ? r.error.data.message : "request failed");
				return r.result;
			});
	}

	function start() {
		if (document.getElementById("ai-platform-chat")) return;
		jsonRpc("/ai_platform_chat/boot", {})
			.then(function (chat) {
				if (!chat || !chat.offer) return;
				var tag = document.createElement("script");
				tag.id = "ai-platform-chat";
				tag.src = chat.src;
				tag.async = true;
				tag.dataset.tokenUrl = "/ai_platform_chat/token";
				tag.dataset.person = chat.person;
				document.head.appendChild(tag);
			})
			.catch(function () {
				/* any problem here only means no chat button */
			});
	}

	if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
	else start();
})();
