// src/api/queries/subcategories/useSubcategoryMutations.js
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { subcategoriesAPI } from "@/api";

export const useSubcategoryMutations = (categoryId) => {
  const queryClient = useQueryClient();

  const createSubcategory = useMutation({
    mutationFn: subcategoriesAPI.create,
    onSuccess: () => queryClient.invalidateQueries(["subcategories", categoryId]),
  });

  const updateSubcategory = useMutation({
    mutationFn: ({ id, data }) => subcategoriesAPI.update(id, data),
    onSuccess: () => queryClient.invalidateQueries(["subcategories", categoryId]),
  });

  const deleteSubcategory = useMutation({
    mutationFn: subcategoriesAPI.delete,
    onSuccess: () => queryClient.invalidateQueries(["subcategories", categoryId]),
  });

  return { createSubcategory, updateSubcategory, deleteSubcategory };
};