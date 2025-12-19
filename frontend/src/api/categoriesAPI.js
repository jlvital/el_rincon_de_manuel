// src/api/categoriesAPI.js
import client from "./client";

export const categoriesAPI = {
  getAll: async () => {
    const response = await client.get("/categories/");
    return response.data;
  },
  getById: async (categoryId) => {
    const response = await client.get(`/categories/${categoryId}`);
    return response.data;
  },
};
