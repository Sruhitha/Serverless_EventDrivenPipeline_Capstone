import { Link, useLocation } from "react-router-dom";

export const OrderSuccessPage = () => {
    const location = useLocation();
    const order = location.state?.order;

    return (
        <section className="container py-16">
            <div className="max-w-xl mx-auto bg-white rounded-xl shadow-lg p-8 text-center">
                <div className="text-6xl mb-4">✅</div>
                <h2 className="text-3xl font-bold mb-3">Order Placed Successfully</h2>
                <p className="text-gray-600 mb-6">
                    Your test order has been created successfully.
                </p>

                {order && (
                    <div className="bg-gray-50 rounded-lg p-4 text-left mb-6">
                        <p><strong>Order ID:</strong> {order.id}</p>
                        <p><strong>Customer:</strong> {order.customer?.fullName}</p>
                        <p><strong>Total:</strong> ${order.totals?.total?.toFixed(2)}</p>
                        <p><strong>Payment:</strong> {order.paymentMethod}</p>
                    </div>
                )}

                <Link to="/" className="bg-yellow-500 text-white px-6 py-3 rounded-lg font-medium">
                    Continue Shopping
                </Link>
            </div>
        </section>
    );
};
