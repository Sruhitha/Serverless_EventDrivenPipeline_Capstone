import { Link } from "react-router-dom";
import { addToCart } from "@/utils/cart";

export const ProductCard = ({ id, name, description, price }) => {
    const handleAddToCart = async (event) => {
        event.preventDefault();
        await addToCart({ id, name, description, price });
        alert(`${name} added to cart`);
    };

    return (
        <article className="w-80 h-[22rem] shadow-xl rounded-xl overflow-hidden bg-white">
            <Link to={`/product/${id}`}>
                <div className="w-full h-[60%] overflow-hidden rounded-t-xl">
                    <img
                        src="https://images.unsplash.com/photo-1523275335684-37898b6baf30?ixlib=rb-4.0.3&ixid=MnwxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8&auto=format&fit=crop&w=1099&q=80"
                        className="w-full h-full object-cover"
                        alt={name}
                    />
                </div>
                <div className="px-4 py-3">
                    <p className="font-bold capitalize">{name}</p>
                    <p className="text-sm text-gray-600 line-clamp-2">{description}</p>
                    <p className="mt-2 font-semibold text-yellow-600">${Number(price || 0).toFixed(2)}</p>
                </div>
            </Link>
            <div className="px-4 pb-4">
                <button
                    type="button"
                    onClick={handleAddToCart}
                    className="w-full bg-yellow-500 text-white rounded-lg py-2 font-medium hover:bg-yellow-600"
                >
                    Add to Cart
                </button>
            </div>
        </article>
    )
}