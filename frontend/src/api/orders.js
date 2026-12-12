import api from "./client";

export const getAddresses = () =>
  api.get("/auth/addresses/").then((r) => r.data);
export const createAddress = (data) =>
  api.post("/auth/addresses/", data).then((r) => r.data);
export const createOrder = (data) =>
  api.post("/orders/", data).then((r) => r.data);
export const getOrders = () => api.get("/orders/").then((r) => r.data);
export const getOrder = (id) => api.get(`/orders/${id}/`).then((r) => r.data);
export const getPaymentConfig = () =>
  api.get("/orders/payment-config/").then((r) => r.data);
export const cancelOrder = (id) =>
  api.post(`/orders/${id}/cancel/`).then((r) => r.data);
export const verifyPayment = (id, data) =>
  api.post(`/orders/${id}/verify-payment/`, data).then((r) => r.data);
export const completeDemoPayment = (id) =>
  api.post(`/orders/${id}/demo-payment/`).then((r) => r.data);
export const getQuote = (data) =>
  api.post("/orders/quote/", data).then((r) => r.data);
