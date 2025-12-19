// src/api/queries/subcategories/useSubcategories.js
import { useQuery } from "@tanstack/react-query";
import { subcategoriesAPI } from "@/api";

export const useSubcategories = (categoryId) => {
  return useQuery({
    queryKey: ["subcategories", categoryId],
    queryFn: () => subcategoriesAPI.getAll(categoryId),
    enabled: !!categoryId,
    staleTime: 1000 * 60 * 5,
  });
};
