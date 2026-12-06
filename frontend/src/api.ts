import axios from "axios";

const API_URL = "http://localhost:8000";

export async function login(email: string, password: string) {
  const { data } = await axios.post(`${API_URL}/api/auth/login`, { email, password });
  localStorage.setItem("token", data.token);
  return data;
}

export const listProducts = () => fetch("/api/products").then((r) => r.json());

export const getProduct = (id: string) => fetch(`/api/products/${id}`).then((r) => r.json());

export const deleteProduct = (id: string) => fetch(`/api/products/${id}`, { method: "DELETE" });

export const getCart = () => fetch("/api/cart");

export const placeOrder = (cart: string) => axios.post("/api/orders", { cart });

export const cancelOrder = (id: string) => axios.delete(`/api/orders/${id}`);

export const charge = (orderId: string, cents: number) =>
  fetch("/api/payments/charge", { method: "POST", body: JSON.stringify({ orderId, cents }) });

export const refund = (orderId: string) =>
  fetch(`/api/payments/${orderId}/refund`, { method: "POST" });
