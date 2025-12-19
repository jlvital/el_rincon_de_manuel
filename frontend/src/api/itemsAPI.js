// src/api/itemsAPI.js
import client from "./client";

export const itemsAPI = {
  getAll: async ({ category, subcategory, season, page, limit } = {}) => {
    const params = { category, subcategory, season, page, limit };
    const response = await client.get("/items", { params });
    return response.data;
  },
  getById: async (itemId) => {
    const response = await client.get(`/items/${itemId}`);
    return response.data;
  },
  create: async (data) => {
    const response = await client.post("/items", data);
    return response.data;
  },
  update: async (itemId, data) => {
    const response = await client.put(`/items/${itemId}`, data);
    return response.data;
  },
  delete: async (itemId) => {
    const response = await client.delete(`/items/${itemId}`);
    return response.data;
  },
  getStats: async () => {
    const response = await client.get("/items/stats");
    return response.data;
  },
};
