import { useCategories } from "./useCategories";
import { useSubcategories } from "../subcategories/useSubcategories";
import { useQueries } from "@tanstack/react-query";

/**
 * Hook para traer categorías y sus subcategorías de manera segura
 */
export const useCategoriesWithSubcategories = () => {
  const { data: categories = [], isLoading: loadingCategories, error: categoriesError } = useCategories();

  // Usar useQueries para obtener subcategorías de todas las categorías
  const subcategoriesQueries = useQueries({
    queries: categories.map(cat => ({
      queryKey: ["subcategories", cat.id],
      queryFn: () => fetchSubcategories(cat.id),
      enabled: !!cat.id
    }))
  });

  // Función que obtiene subcategorías usando tu hook existente
  async function fetchSubcategories(categoryId) {
    const { data } = useSubcategories(categoryId); // debe ser un hook que devuelva data y loading
    return data || [];
  }

  // Mapear subcategorías por categoría
  const subcategoriesMap = {};
  categories.forEach((cat, index) => {
    subcategoriesMap[cat.id] = subcategoriesQueries[index]?.data || [];
  });

  // Helper para buscar subcategoría por ID
  const getSubcategoryById = (id) => {
    for (const subs of Object.values(subcategoriesMap)) {
      const sub = subs.find(s => s.id === id);
      if (sub) return sub;
    }
    return null;
  };

  return { categories, subcategoriesMap, loadingCategories, categoriesError, getSubcategoryById };
};
