import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getOrders } from "@/utils/orders";

export const OrdersPage = () => {
    const [orders, setOrders] = useState([]);

    useEffect(() => {
        const loadOrders = async () => {
            const data = await getOrders();
            setOrders(data);
        };
        loadOrders();
    }, []);

    if (!orders.length) {
        return (
            <section className="container py-16 text-center">
                <p className="text-3xl font-bold mb-3">No orders yet</p>
                <p className="text-gray-600 mb-6">Your test orders will appear here.</p>
                <Link to="/" className="bg-yellow-500 text-white px-6 py-3 rounded-lg font-medium">
                    Start Shopping
                </Link>
            </section>
        );
    }

    return (
        <section className="container py-12">
            <h2 className="text-3xl font-bold mb-6">My Orders</h2>
            <div className="space-y-4">
                {orders.map((order) => (
                    <div key={order.id} className="bg-white rounded-xl shadow-md p-5">
                        <div className="flex justify-between gap-4 flex-wrap mb-2">
                            <div>
                                <p className="font-bold">Order {order.id}</p>
                                <p className="text-sm text-gray-500">{new Date(order.created_at || Date.now()).toLocaleString()}</p>
                            </div>
                            <span className="bg-green-100 text-green-700 px-3 py-1 rounded-full text-sm font-medium">
                                {order.status || "Paid"}
                            </span>
                        </div>

                        <div className="space-y-2 mt-4">
                            {order.items?.map((item) => (
                                <div key={`${order.id}-${item.id}`} className="flex justify-between text-sm text-gray-700">
                                    <span>Product {item.product_id} x {item.quantity}</span>
                                    <span>${(Number(item.unit_price || 0) * Number(item.quantity || 1)).toFixed(2)}</span>
                                </div>
                            ))}
                        </div>

                        <div className="flex justify-between pt-4 mt-4 border-t font-semibold">
                            <span>Total</span>
                            <span>${Number(order.total_amount || 0).toFixed(2)}</span>
                        </div>
                    </div>
                ))}
            </div>
        </section>
    );
};
