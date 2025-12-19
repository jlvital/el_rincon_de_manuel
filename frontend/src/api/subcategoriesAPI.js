// src/api/subcategoriesAPI.js
import client from "./client";

export const subcategoriesAPI = {
  getAll: async (categoryId) => {
    if (!categoryId) return [];
    const response = await client.get(`/subcategories/${categoryId}`);
    return response.data;
  },
  getById: async (subcategoryId) => {
    const response = await client.get(`/subcategories/${subcategoryId}`);
    return response.data;
  },
  create: async (data) => {
    const response = await client.post("/subcategories/", data);
    return response.data;
  },
  update: async (subcategoryId, data) => {
    const response = await client.put(`/subcategories/${subcategoryId}`, data);
    return response.data;
  },
  delete: async (subcategoryId) => {
    const response = await client.delete(`/subcategories/${subcategoryId}`);
    return response.data;
  },
};
