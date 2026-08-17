import { useEffect, useMemo, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { authService } from "@/services/auth.service";
import { getCartItems } from "@/utils/cart";
import { saveOrder } from "@/utils/orders";

const initialForm = {
    fullName: "",
    email: "",
    address: "",
    city: "",
    postalCode: "",
    paymentMethod: "Cash on Delivery"
};

export const CheckoutPage = () => {
    const navigate = useNavigate();
    const [items, setItems] = useState([]);
    const [isLoadingCart, setIsLoadingCart] = useState(true);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [form, setForm] = useState(initialForm);
    const [error, setError] = useState("");

    useEffect(() => {
        const loadCart = async () => {
            try {
                const cartItems = await getCartItems();
                setItems(Array.isArray(cartItems) ? cartItems : []);
            } finally {
                setIsLoadingCart(false);
            }
        };
        loadCart();
    }, []);

    const totals = useMemo(() => {
        const itemCount = items.reduce((sum, item) => sum + Number(item.quantity || 1), 0);
        const subtotal = items.reduce((sum, item) => sum + Number(item.price || 0) * Number(item.quantity || 1), 0);
        const shipping = itemCount ? 12.5 : 0;
        const total = subtotal + shipping;

        return { itemCount, subtotal, shipping, total };
    }, [items]);

    if (isLoadingCart) {
        return (
            <section className="container py-16 text-center">
                <p className="text-2xl font-semibold">Loading checkout...</p>
            </section>
        );
    }

    if (!items.length) {
        return (
            <section className="container py-16 text-center">
                <p className="text-3xl font-bold mb-3">No items to checkout</p>
                <p className="text-gray-600 mb-6">Add products to your cart first.</p>
                <Link to="/" className="bg-yellow-500 text-white px-6 py-3 rounded-lg font-medium">
                    Back to Shop
                </Link>
            </section>
        );
    }

    const handleChange = (event) => {
        const { name, value } = event.target;
        setForm((prev) => ({ ...prev, [name]: value }));
    };

    const handleSubmit = async (event) => {
        event.preventDefault();
        if (isSubmitting) {
            return;
        }

        setError("");
        setIsSubmitting(true);

        try {
            if (!form.fullName || !form.email || !form.address || !form.city || !form.postalCode) {
                setError("Please fill in all required fields.");
                return;
            }

            const user = authService.getUser();
            const userId = Number(user?.id || user?.user_id || 0);

            if (!userId) {
                setError("Please log in before checkout.");
                return;
            }

            const order = {
                id: `TEST-${Date.now()}`,
                createdAt: new Date().toISOString(),
                customer: {
                    fullName: form.fullName,
                    email: form.email,
                    address: form.address,
                    city: form.city,
                    postalCode: form.postalCode,
                },
                paymentMethod: form.paymentMethod,
                items,
                totals,
                userId,
            };

            const serverOrder = await saveOrder(order);
            if (!serverOrder || serverOrder.detail || serverOrder.error) {
                setError(serverOrder?.detail || serverOrder?.error || "Unable to place order.");
                return;
            }

            navigate("/order-success", { state: { order: serverOrder || order } });
        } catch (submitError) {
            setError(submitError?.message || "Unable to place order.");
        } finally {
            setIsSubmitting(false);
        }
    };

    return (
        <section className="container py-12">
            <div className="grid lg:grid-cols-[1.3fr_0.7fr] gap-8">
                <form onSubmit={handleSubmit} className="bg-white rounded-xl shadow-md p-6 space-y-4">
                    <h2 className="text-2xl font-bold">Checkout</h2>

                    <div className="grid md:grid-cols-2 gap-4">
                        <div>
                            <label className="block text-sm font-medium mb-1">Full Name</label>
                            <input name="fullName" value={form.fullName} onChange={handleChange} className="w-full border rounded-lg px-3 py-2" required />
                        </div>
                        <div>
                            <label className="block text-sm font-medium mb-1">Email</label>
                            <input type="email" name="email" value={form.email} onChange={handleChange} className="w-full border rounded-lg px-3 py-2" required />
                        </div>
                    </div>

                    <div>
                        <label className="block text-sm font-medium mb-1">Address</label>
                        <input name="address" value={form.address} onChange={handleChange} className="w-full border rounded-lg px-3 py-2" required />
                    </div>

                    <div className="grid md:grid-cols-2 gap-4">
                        <div>
                            <label className="block text-sm font-medium mb-1">City</label>
                            <input name="city" value={form.city} onChange={handleChange} className="w-full border rounded-lg px-3 py-2" required />
                        </div>
                        <div>
                            <label className="block text-sm font-medium mb-1">Postal Code</label>
                            <input name="postalCode" value={form.postalCode} onChange={handleChange} className="w-full border rounded-lg px-3 py-2" required />
                        </div>
                    </div>

                    <div>
                        <label className="block text-sm font-medium mb-1">Payment Method</label>
                        <select name="paymentMethod" value={form.paymentMethod} onChange={handleChange} className="w-full border rounded-lg px-3 py-2">
                            <option>Cash on Delivery</option>
                            <option>Card</option>
                            <option>UPI</option>
                        </select>
                    </div>

                    {error && <p className="text-red-500 text-sm">{error}</p>}

                    <button
                        type="submit"
                        disabled={isSubmitting}
                        className="w-full bg-yellow-500 text-white rounded-lg py-3 font-semibold disabled:opacity-60 disabled:cursor-not-allowed"
                    >
                        {isSubmitting ? "Placing Order..." : "Place Order"}
                    </button>
                </form>

                <aside className="bg-white rounded-xl shadow-md p-6 h-fit">
                    <h3 className="text-xl font-bold mb-4">Order Summary</h3>

                    <div className="space-y-3 mb-5">
                        {items.map((item) => (
                            <div key={item.id} className="flex justify-between text-sm text-gray-700">
                                <span>
                                    {item.name} x {item.quantity}
                                </span>
                                <span>${(Number(item.price || 0) * Number(item.quantity || 1)).toFixed(2)}</span>
                            </div>
                        ))}
                    </div>

                    <div className="space-y-2 border-t pt-4 text-sm">
                        <div className="flex justify-between">
                            <span>Items</span>
                            <span>{totals.itemCount}</span>
                        </div>
                        <div className="flex justify-between">
                            <span>Subtotal</span>
                            <span>${totals.subtotal.toFixed(2)}</span>
                        </div>
                        <div className="flex justify-between">
                            <span>Shipping</span>
                            <span>${totals.shipping.toFixed(2)}</span>
                        </div>
                        <div className="flex justify-between text-lg font-bold pt-3 border-t">
                            <span>Total</span>
                            <span>${totals.total.toFixed(2)}</span>
                        </div>
                    </div>
                </aside>
            </div>
        </section>
    );
};
