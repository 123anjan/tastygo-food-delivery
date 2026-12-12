import api from "./client";

export const getCategories = () => api.get("/categories/").then((r) => r.data);
export const getRestaurants = (params) =>
  api.get("/restaurants/", { params }).then((r) => r.data);
export const getDishes = (params) =>
  api.get("/dishes/", { params }).then((r) => r.data);
export const getRestaurant = (slug) =>
  api.get(`/restaurants/${slug}/`).then((r) => r.data);
