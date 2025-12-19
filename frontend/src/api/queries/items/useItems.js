// src/api/queries/items/useItems.js
import { useQuery } from "@tanstack/react-query";
import { itemsAPI } from "@/api";

export const useItems = (filters) => {
  return useQuery({
    queryKey: ["items", filters],
    queryFn: () => itemsAPI.getAll(filters),
    keepPreviousData: true, // evita parpadeo al paginar
    staleTime: 1000 * 60 * 2,
  });
};
