const API_URL = "http://localhost:8000";

export async function apiRequest(path, options = {}) {
    const response = await fetch(`${API_URL}${path}`, {
        ...options,

        credentials: "include",

        headers: {
            "Content-Type": "application/json",
            ...(options.headers || {}),
        },
    });

    if (!response.ok) {
        const error = await response.json().catch(() => null);
        let errorMessage = "Błąd requestu.";

        if (error && error.detail) {
            if (Array.isArray(error.detail)) {
                errorMessage = error.detail.map(err => err.msg.replace("Value error, ", "")).join(", ");
            }
            else if (typeof error.detail === "string") {
                errorMessage = error.detail;
            }
        }
        throw new Error(errorMessage);
    }
    if (response.status === 204) {
        return null;
    }

    return response.json();
}

export function apiGet(path) {
    return apiRequest(path, { method: "GET" });
}

export function apiPost(path, data) {
    return apiRequest(path, {
        method: "POST",
        body: JSON.stringify(data),
    });
}

export function apiDelete(path) {
    return apiRequest(path, { method: "DELETE" });
}

export function apiPatch(path, data) {
    return apiRequest(path, {
        method: "PATCH",
        body: JSON.stringify(data),
    });
}