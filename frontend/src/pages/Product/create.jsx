import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { productsService } from "@/services/products.service";

export const ProductCreate = () => {
    const navigate = useNavigate();
    const [form, setForm] = useState({
        name: "",
        description: "",
        price: ""
    });
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");

    const handleChange = (event) => {
        const { name, value } = event.target;
        setForm((prev) => ({ ...prev, [name]: value }));
    };

    const handleSubmit = async (event) => {
        event.preventDefault();
        setLoading(true);
        setError("");

        try {
            const payload = {
                name: form.name,
                description: form.description,
                price: Number(form.price || 0)
            };

            const createdProduct = await productsService.createProduct(payload);
            if (createdProduct && createdProduct.id) {
                navigate(`/product/${createdProduct.id}`);
                return;
            }

            throw new Error("Product creation failed");
        } catch (err) {
            setError(err.message || "Unable to create product");
        } finally {
            setLoading(false);
        }
    };

    return (
        <section className="container py-12">
            <div className="max-w-xl mx-auto bg-white shadow-xl rounded-xl p-8">
                <h2 className="text-2xl font-bold mb-6">Create Product</h2>

                <form onSubmit={handleSubmit} className="space-y-4">
                    <div>
                        <label className="block text-sm font-medium mb-1">Name</label>
                        <input
                            name="name"
                            value={form.name}
                            onChange={handleChange}
                            className="w-full border rounded-lg px-3 py-2"
                            required
                        />
                    </div>

                    <div>
                        <label className="block text-sm font-medium mb-1">Description</label>
                        <textarea
                            name="description"
                            value={form.description}
                            onChange={handleChange}
                            className="w-full border rounded-lg px-3 py-2"
                            rows="4"
                            required
                        />
                    </div>

                    <div>
                        <label className="block text-sm font-medium mb-1">Price</label>
                        <input
                            type="number"
                            name="price"
                            step="0.01"
                            min="0"
                            value={form.price}
                            onChange={handleChange}
                            className="w-full border rounded-lg px-3 py-2"
                            required
                        />
                    </div>

                    {error && <p className="text-red-500 text-sm">{error}</p>}

                    <button
                        type="submit"
                        disabled={loading}
                        className="w-full bg-yellow-500 text-white rounded-lg py-3 font-semibold disabled:opacity-60"
                    >
                        {loading ? "Creating..." : "Create Product"}
                    </button>
                </form>
            </div>
        </section>
    );
};