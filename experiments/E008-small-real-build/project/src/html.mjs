export const esc = (value) => String(value ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

const STYLE = `body{font:16px/1.5 system-ui;margin:2rem auto;max-width:56rem;padding:0 1rem;color:#1d2a22}
nav a{margin-right:1rem}table{border-collapse:collapse;width:100%}th,td{text-align:left;padding:.5rem;border-bottom:1px solid #d5ddd7}
.late{color:#9b2c1f;font-weight:600}.empty{color:#5d6b62}`;

export const page = (title, body) => `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>${esc(title)} · Tool library</title><style>${STYLE}</style></head>
<body><nav><a href="/">Home</a><a href="/tools">Tools</a></nav><main><h1>${esc(title)}</h1>
${body}
</main></body></html>`;

/** `rows` hold HTML that is already safe: pass every value from a person through esc() first. */
export const table = (heads, rows, none = "Nothing here.") =>
	rows.length === 0
		? `<p class="empty">${esc(none)}</p>`
		: `<table><thead><tr>${heads.map((h) => `<th>${esc(h)}</th>`).join("")}</tr></thead><tbody>${rows.map((r) => `<tr>${r.map((c) => `<td>${c}</td>`).join("")}</tr>`).join("")}</tbody></table>`;
