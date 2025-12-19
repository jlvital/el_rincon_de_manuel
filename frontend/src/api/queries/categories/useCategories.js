// src/api/queries/categories/useCategories.js
import { useQuery } from "@tanstack/react-query";
import { categoriesAPI } from "@/api";

export const useCategories = () => {
  return useQuery({
    queryKey: ["categories"],
    queryFn: categoriesAPI.getAll,
    staleTime: 1000 * 60 * 5, // 5 minutos
    retry: 1,
  });
};
