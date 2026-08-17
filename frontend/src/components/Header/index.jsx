import { Link, useNavigate } from "react-router-dom";
import { FaShoppingCart } from "react-icons/fa";
import { useEffect, useState } from "react";
import { getCartCount } from "@/utils/cart";
import { authService } from "@/services/auth.service";

export const Header = () => {
    const navigate = useNavigate();
    const [cartCount, setCartCount] = useState(0);
    const [user, setUser] = useState(authService.getUser());

    useEffect(() => {
        const refresh = async () => {
            setCartCount(await getCartCount());
            setUser(authService.getUser());
        };

        refresh();
        window.addEventListener('storage', refresh);
        window.addEventListener('auth:updated', refresh);
        window.addEventListener('cart:updated', refresh);
        return () => {
            window.removeEventListener('storage', refresh);
            window.removeEventListener('auth:updated', refresh);
            window.removeEventListener('cart:updated', refresh);
        };
    }, []);

    const handleLogout = () => {
        authService.logout();
        setUser(null);
        setCartCount(0);
        navigate("/login", { replace: true });
    };

    return (
        <header className="w-full h-16">
            <nav className="container w-full h-full flex items-center justify-between">
                <Link to="/" className="text-black/50 text-xl">
                    <b className="text-yellow-500">Shop</b><b>y</b>
                </Link>

                <div className="flex items-center gap-4">
                    <Link to="/product/create" className="text-sm font-medium text-gray-700 hover:text-yellow-600">
                        Add Product
                    </Link>
                    <Link to="/orders" className="text-sm font-medium text-gray-700 hover:text-yellow-600">
                        Orders
                    </Link>

                    <Link to="/cart" className="relative text-2xl text-gray-400 hover:text-yellow-600">
                        <FaShoppingCart />
                        {cartCount > 0 && (
                            <span className="absolute -top-2 -right-2 bg-yellow-500 text-white text-xs rounded-full h-5 w-5 flex items-center justify-center">
                                {cartCount}
                            </span>
                        )}
                    </Link>

                    {user ? (
                        <>
                            <span className="hidden md:inline text-sm font-medium text-gray-700">
                                {user.email || "User"}
                            </span>
                            <button
                                type="button"
                                onClick={handleLogout}
                                className="btn bg-gray-800 text-white rounded-lg w-32"
                            >
                                Logout
                            </button>
                        </>
                    ) : (
                        <Link
                            to="/login"
                            className="btn bg-yellow-500 text-white rounded-lg w-32"
                        >
                            Login
                        </Link>
                    )}
                </div>
            </nav>
        </header>
    )
}