import { authService } from "@/services/auth.service";
import { commerceService } from "@/services/commerce.service";

const notifyCartUpdate = () => {
  if (typeof window !== "undefined") {
    window.dispatchEvent(new Event("cart:updated"));
  }
};

export const getCartItems = async () => {
  const user = authService.getUser();
  const userId = Number(user?.id || user?.user_id || 0);

  if (!userId) {
    return [];
  }

  try {
    const cart = await commerceService.getCart(userId);
    if (!cart || !Array.isArray(cart.items)) {
      return [];
    }

    if (!cart.items.length) {
      return [];
    }

    return cart.items.map((item) => ({
      id: item.product_id,
      product_id: item.product_id,
      dbId: item.id,
      name: `Product ${item.product_id}`,
      price: item.price_at_time,
      quantity: item.quantity,
    }));
  } catch (error) {
    return [];
  }
};

export const updateCartItems = () => {
  return [];
};

export const addToCart = async (product) => {
  const user = authService.getUser();
  const userId = Number(user?.id || user?.user_id || 0);

  if (!userId) {
    throw new Error("Please log in before adding to cart.");
  }

  const result = await commerceService.addToCart(userId, product.id, 1);
  notifyCartUpdate();
  return result;
};

export const getCartCount = async () => {
  const user = authService.getUser();
  const userId = Number(user?.id || user?.user_id || 0);

  if (!userId) {
    return 0;
  }

  try {
    const cart = await commerceService.getCart(userId);
    if (!cart || !Array.isArray(cart.items)) {
      return 0;
    }

    if (!cart.items.length) {
      return 0;
    }

    return cart.items.reduce((total, item) => total + Number(item.quantity || 1), 0);
  } catch (error) {
    return 0;
  }
};
