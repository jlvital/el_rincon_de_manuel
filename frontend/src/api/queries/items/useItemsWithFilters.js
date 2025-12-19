import { useItems } from "./useItems";

/**
 * Hook para obtener ítems filtrados por categoría, subcategoría o temporada.
 * Parámetros opcionales. Evita errores si no se pasa ningún filtro.
 */
export const useItemsWithFilters = (filters = {}) => {
  const safeFilters = filters || {};
  const { data: items = [], isLoading, error, refetch } = useItems(safeFilters);

  /**
   * Refetch seguro, acepta filtros opcionales
   */
  const refetchItems = async (newFilters = {}) => {
    await refetch(newFilters || {});
  };

  return { items, loading: isLoading, error, refetch: refetchItems };
};
