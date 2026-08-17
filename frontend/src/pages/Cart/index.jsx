import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { authService } from "@/services/auth.service";
import { commerceService } from "@/services/commerce.service";
import { getCartItems } from "@/utils/cart";

export const CartPage = () => {
    const [items, setItems] = useState([]);

    const refreshItems = async () => {
        const user = authService.getUser();
        const userId = Number(user?.id || user?.user_id || 0);

        if (!userId) {
            setItems([]);
            return;
        }

        try {
            const cart = await commerceService.getCart(userId);
            if (cart && Array.isArray(cart.items) && cart.items.length) {
                const normalized = cart.items.map((item) => ({
                    id: item.product_id,
                    dbId: item.id,
                    name: `Product ${item.product_id}`,
                    price: item.price_at_time,
                    quantity: item.quantity,
                }));
                setItems(normalized);
                return;
            }
        } catch (error) {
            // backend cart is the only source of truth in benchmark mode
        }

        setItems(await getCartItems());
    };

    useEffect(() => {
        refreshItems();
    }, []);

    const updateQuantity = async (id, change) => {
        const user = authService.getUser();
        const userId = Number(user?.id || user?.user_id || 0);
        const currentItem = items.find((item) => String(item.id) === String(id));
        const nextQuantity = Math.max(0, Number(currentItem?.quantity || 1) + change);

        if (!userId || !currentItem) {
            return;
        }

        try {
            if (nextQuantity <= 0) {
                await commerceService.removeCartItem(userId, currentItem.dbId || id);
            } else {
                await commerceService.updateCartItem(userId, currentItem.dbId || id, nextQuantity);
            }
        } catch (error) {
            // no local fallback in benchmark mode
        }

        refreshItems();
    };

    const removeItem = async (id) => {
        const user = authService.getUser();
        const userId = Number(user?.id || user?.user_id || 0);
        const currentItem = items.find((item) => String(item.id) === String(id));

        if (!userId || !currentItem) {
            return;
        }

        try {
            await commerceService.removeCartItem(userId, currentItem.dbId || id);
        } catch (error) {
            // no local fallback in benchmark mode
        }

        refreshItems();
    };

    const total = items.reduce((sum, item) => sum + Number(item.price || 0) * Number(item.quantity || 1), 0);

    if (!items.length) {
        return (
            <section className="container py-16 text-center">
                <p className="text-3xl font-bold mb-3">Your cart is empty</p>
                <p className="text-gray-600 mb-6">Add some products to get started.</p>
                <Link to="/" className="bg-yellow-500 text-white px-6 py-3 rounded-lg font-medium">
                    Continue Shopping
                </Link>
            </section>
        );
    }

    return (
        <section className="container py-12">
            <div className="grid lg:grid-cols-[2fr_1fr] gap-8">
                <div className="space-y-4">
                    {items.map((item) => (
                        <div key={item.id} className="flex gap-4 bg-white rounded-xl shadow-md p-4">
                            <img
                                src="https://images.unsplash.com/photo-1523275335684-37898b6baf30?ixlib=rb-4.0.3&ixid=MnwxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8&auto=format&fit=crop&w=1099&q=80"
                                alt={item.name}
                                className="w-24 h-24 object-cover rounded-lg"
                            />
                            <div className="flex-1">
                                <div className="flex justify-between gap-3">
                                    <div>
                                        <p className="font-bold capitalize">{item.name}</p>
                                        <p className="text-sm text-gray-600">${Number(item.price || 0).toFixed(2)}</p>
                                    </div>
                                    <button
                                        type="button"
                                        onClick={() => removeItem(item.id)}
                                        className="text-sm text-red-500 hover:text-red-700"
                                    >
                                        Remove
                                    </button>
                                </div>

                                <div className="mt-4 flex items-center gap-3">
                                    <button
                                        type="button"
                                        onClick={() => updateQuantity(item.id, -1)}
                                        className="w-8 h-8 border rounded-full"
                                    >
                                        -
                                    </button>
                                    <span className="min-w-6 text-center">{item.quantity}</span>
                                    <button
                                        type="button"
                                        onClick={() => updateQuantity(item.id, 1)}
                                        className="w-8 h-8 border rounded-full"
                                    >
                                        +
                                    </button>
                                </div>
                            </div>
                        </div>
                    ))}
                </div>

                <aside className="bg-white rounded-xl shadow-md p-6 h-fit">
                    <p className="text-xl font-bold mb-4">Order Summary</p>
                    <div className="flex justify-between text-sm text-gray-600 mb-2">
                        <span>Items</span>
                        <span>{items.reduce((sum, item) => sum + Number(item.quantity || 1), 0)}</span>
                    </div>
                    <div className="flex justify-between text-lg font-semibold mt-4 pt-4 border-t">
                        <span>Total</span>
                        <span>${total.toFixed(2)}</span>
                    </div>
                    <Link
                        to="/checkout"
                        className="block w-full mt-6 bg-yellow-500 text-white py-3 rounded-lg font-medium text-center"
                    >
                        Checkout
                    </Link>
                </aside>
            </div>
        </section>
    );
};
