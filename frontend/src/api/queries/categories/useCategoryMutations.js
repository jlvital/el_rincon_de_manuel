// src/api/queries/categories/useCategoryMutations.js
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { categoriesAPI } from "@/api";

export const useCategoryMutations = () => {
  const queryClient = useQueryClient();

  const createCategory = useMutation({
    mutationFn: categoriesAPI.create,
    onSuccess: () => queryClient.invalidateQueries(["categories"]),
  });

  const updateCategory = useMutation({
    mutationFn: ({ id, data }) => categoriesAPI.update(id, data),
    onSuccess: () => queryClient.invalidateQueries(["categories"]),
  });

  const deleteCategory = useMutation({
    mutationFn: categoriesAPI.delete,
    onSuccess: () => queryClient.invalidateQueries(["categories"]),
  });

  return { createCategory, updateCategory, deleteCategory };
};
