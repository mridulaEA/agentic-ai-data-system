/**
 * Shared API helper for the Agentic AI Data System frontend.
 */
async function api(url, method = 'GET', body = null) {
    const opts = {
        method,
        headers: { 'Content-Type': 'application/json' },
    };
    if (body) opts.body = JSON.stringify(body);

    const response = await fetch(url, opts);
    if (!response.ok) {
        let detail = '';
        try {
            const err = await response.json();
            detail = err.detail || JSON.stringify(err);
        } catch {
            detail = response.statusText;
        }
        throw new Error(detail);
    }
    return response.json();
}
