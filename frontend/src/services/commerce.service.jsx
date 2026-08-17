import { API_URL } from "@/api";

export class CommerceService {
    async getCart(userId) {
        const response = await fetch(`${API_URL}/api/v1/commerce/cart/${userId}`);
        if (!response.ok) {
            return { detail: "Cart not found" };
        }
        return response.json();
    }

    async addToCart(userId, productId, quantity = 1) {
        const response = await fetch(`${API_URL}/api/v1/commerce/cart/${userId}/items`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ product_id: Number(productId), quantity: Number(quantity) })
        });

        if (!response.ok) {
            const error = await response.json().catch(() => ({}));
            return { error: error.detail || "Unable to add item to cart." };
        }

        return response.json();
    }

    async updateCartItem(userId, itemId, quantity) {
        const response = await fetch(`${API_URL}/api/v1/commerce/cart/${userId}/items/${itemId}?quantity=${Number(quantity)}`, {
            method: "PUT"
        });

        return response.json();
    }

    async removeCartItem(userId, itemId) {
        const response = await fetch(`${API_URL}/api/v1/commerce/cart/${userId}/items/${itemId}`, {
            method: "DELETE"
        });

        return response.json();
    }

    async checkout(userId, payload = {}) {
        const response = await fetch(`${API_URL}/api/v1/commerce/checkout/${userId}`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                payment_method: payload.payment_method || "cash"
            })
        });

        if (!response.ok) {
            const error = await response.json().catch(() => ({}));
            return { detail: error.detail || "Unable to place order." };
        }

        return response.json();
    }

    async getOrders(userId) {
        const response = await fetch(`${API_URL}/api/v1/commerce/orders/${userId}`);
        return response.json();
    }

    async getPayments(userId) {
        const response = await fetch(`${API_URL}/api/v1/commerce/payments/${userId}`);
        return response.json();
    }
}

export const commerceService = new CommerceService();
