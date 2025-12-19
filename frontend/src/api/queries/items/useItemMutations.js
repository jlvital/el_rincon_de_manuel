// src/api/queries/items/useItemMutations.js
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { itemsAPI } from "@/api";

export const useItemMutations = (filters) => {
  const queryClient = useQueryClient();

  const createItem = useMutation({
    mutationFn: itemsAPI.create,
    onSuccess: () => queryClient.invalidateQueries(["items", filters]),
  });

  const updateItem = useMutation({
    mutationFn: ({ id, data }) => itemsAPI.update(id, data),
    onSuccess: () => queryClient.invalidateQueries(["items", filters]),
  });

  const deleteItem = useMutation({
    mutationFn: itemsAPI.delete,
    onSuccess: () => queryClient.invalidateQueries(["items", filters]),
  });

  return { createItem, updateItem, deleteItem };
};