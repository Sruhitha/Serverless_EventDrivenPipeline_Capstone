import { API_URL } from "@/api";

const TOKEN_KEY = import.meta.env.VITE_TOKEN_KEY || "user_token";
const USER_KEY = import.meta.env.VITE_USER_KEY || "user_profile";

const notifyAuthUpdate = () => {
    if (typeof window !== "undefined") {
        window.dispatchEvent(new Event("auth:updated"));
    }
};

export class AuthService {
    async login(data = {}) {
        const response = await fetch(`${API_URL}/auth/login`, {
            method: "POST",
            body: JSON.stringify(data),
            headers: {
                "Content-Type": "application/json"
            }
        }).then(res => res.json());

        if (response.access_token) {
            localStorage.setItem(TOKEN_KEY, response.access_token);
            notifyAuthUpdate();
        }

        if (response.id || response.email) {
            const user = {
                id: response.id,
                email: response.email,
            };
            localStorage.setItem(USER_KEY, JSON.stringify(user));
            notifyAuthUpdate();
        }

        return response;
    }

    async signup(data = {}) {
        const response = await fetch(`${API_URL}/auth/signup`, {
            method: "POST",
            body: JSON.stringify(data),
            headers: {
                "Content-Type": "application/json"
            }
        }).then(res => res.json());

        if (response.access_token) {
            localStorage.setItem(TOKEN_KEY, response.access_token);
            notifyAuthUpdate();
        }

        if (response.id || response.email) {
            localStorage.setItem(USER_KEY, JSON.stringify({
                id: response.id,
                email: response.email,
            }));
            notifyAuthUpdate();
        }

        return response;
    }

    logout() {
        localStorage.removeItem(TOKEN_KEY);
        localStorage.removeItem(USER_KEY);
        notifyAuthUpdate();
    }

    saveUser(user = undefined) {
        if (!user) return;
        localStorage.setItem(USER_KEY, JSON.stringify(user));
        notifyAuthUpdate();
    }

    getUser() {
        try {
            const value = localStorage.getItem(USER_KEY);
            return value ? JSON.parse(value) : null;
        } catch (err) {
            return null;
        }
    }

    getToken() {
        return localStorage.getItem(TOKEN_KEY);
    }
}

export const authService = new AuthService();