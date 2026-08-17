import { API_URL } from "@/api";

export class ProductsService {
    async getProducts() {
        const response = await fetch(`${API_URL}/api/v1/products`);
        return response.json();
    }

    async getProduct(id) {
        const response = await fetch(`${API_URL}/api/v1/products/${id}`);
        return response.json();
    }

    async createProduct(data = {}) {
        const response = await fetch(`${API_URL}/api/v1/products/`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(data)
        });

        return response.json();
    }

    async updateProduct(id, data = {}) {
        const response = await fetch(`${API_URL}/api/v1/products/${id}`, {
            method: "PUT",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(data)
        });

        return response.json();
    }

    async deleteProduct(id) {
        return fetch(`${API_URL}/api/v1/products/${id}`, {
            method: "DELETE"
        });
    }
}

export const productsService = new ProductsService();