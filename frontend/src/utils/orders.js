import { authService } from "@/services/auth.service";
import { commerceService } from "@/services/commerce.service";

export const getOrders = async () => {
  const user = authService.getUser();
  const userId = Number(user?.id || user?.user_id || 0);

  if (!userId) {
    return [];
  }

  try {
    const orders = await commerceService.getOrders(userId);
    return Array.isArray(orders) ? orders : [];
  } catch (error) {
    return [];
  }
};

export const saveOrder = async (order) => {
  const user = authService.getUser();
  const userId = Number(user?.id || user?.user_id || 0);

  if (!userId) {
    throw new Error("Please log in before placing an order.");
  }

  const result = await commerceService.checkout(userId, {
    payment_method: order.paymentMethod || "cash",
  });

  if (result?.detail || result?.error) {
    throw new Error(result.detail || result.error || "Checkout failed.");
  }

  if (typeof window !== "undefined") {
    window.dispatchEvent(new Event("cart:updated"));
  }

  return result;
};

export const getPayments = async () => {
  const user = authService.getUser();
  const userId = Number(user?.id || user?.user_id || 0);

  if (!userId) {
    return [];
  }

  try {
    const payments = await commerceService.getPayments(userId);
    return Array.isArray(payments) ? payments : [];
  } catch (error) {
    return [];
  }
};
