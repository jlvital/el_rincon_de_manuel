// src/views/SubcategoryItemsView.jsx
import { useState, useEffect, useMemo } from "react";
import { useParams, useNavigate, useLocation } from "react-router-dom";

import ItemCard from "@/components/cards/ItemCard";
import { Search } from "lucide-react";

// Nuevos hooks React Query
import { useCategoriesWithSubcategories } from "@/api/queries/categories/useCategoriesWithSubcategories";
import { useItemsWithFilters } from "@/api/queries/items/useItemsWithFilters";

export default function SubcategoryItemsView() {
  const { subcategoryId } = useParams();
  const navigate = useNavigate();
  const location = useLocation();

  // Obtener categorías + subcategorías con el nuevo hook
  const { getSubcategoryById } = useCategoriesWithSubcategories();
  const subcategory = getSubcategoryById(Number(subcategoryId));

  // Leer temporada desde la URL de forma inicial
  const params = new URLSearchParams(location.search);
  const initialSeason = params.get("season") || "";

  // Filtros locales
  const [search, setSearch] = useState("");
  const [season, setSeason] = useState(initialSeason);
  const [size, setSize] = useState("");
  const [origin, setOrigin] = useState("");
  const [order, setOrder] = useState("nombre");

  // Obtener los ítems filtrados por backend (mínimos filtros)
  const {
    items = [],
    loading,
    error,
    refetch
  } = useItemsWithFilters({
    category: subcategory?.categoria_id,
    subcategory: subcategoryId,
    season
  });

  // === Filtros adicionales locales (search, talla, origen, orden) ===
  const filtered = useMemo(() => {
    let temp = [...items];

    if (search.trim() !== "") {
      temp = temp.filter((it) =>
        it.nombre.toLowerCase().includes(search.toLowerCase())
      );
    }

    if (size) temp = temp.filter((it) => it.talla === size);
    if (origin) temp = temp.filter((it) => it.origen === origin);

    if (order === "nombre") temp.sort((a, b) => a.nombre.localeCompare(b.nombre));
    if (order === "talla") temp.sort((a, b) => (a.talla || "").localeCompare(b.talla || ""));
    if (order === "temporada")
      temp.sort((a, b) => (a.temporada || "").localeCompare(b.temporada || ""));

    return temp;
  }, [items, search, size, origin, order]);

  return (
    <div className="p-4 max-w-5xl mx-auto">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <h1 className="text-2xl font-semibold">
          Ítems de {subcategory?.nombre || "Subcategoría"}
        </h1>

        <button
          onClick={() => navigate(-1)}
          className="px-4 py-2 bg-gray-700 text-white rounded-lg"
        >
          Volver
        </button>
      </div>

      {/* Filtros */}
      <div className="bg-white dark:bg-gray-800 p-4 rounded-xl shadow mb-6 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Buscador */}
        <div className="flex items-center gap-2 bg-gray-100 dark:bg-gray-700 p-2 rounded-lg">
          <Search className="w-5 h-5 text-gray-500" />
          <input
            type="text"
            placeholder="Buscar..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="bg-transparent w-full outline-none"
          />
        </div>

        {/* Temporada */}
        <select
          value={season}
          onChange={(e) => setSeason(e.target.value)}
          className="p-2 rounded-lg bg-gray-100 dark:bg-gray-700"
        >
          <option value="">Todas las temporadas</option>
          <option value="Primavera">Primavera</option>
          <option value="Verano">Verano</option>
          <option value="Otoño">Otoño</option>
          <option value="Invierno">Invierno</option>
        </select>

        {/* Talla */}
        <select
          value={size}
          onChange={(e) => setSize(e.target.value)}
          className="p-2 rounded-lg bg-gray-100 dark:bg-gray-700"
        >
          <option value="">Todas las tallas</option>
          <option value="Primera puesta">Primera puesta</option>
          <option value="1-3 meses">1-3 meses</option>
          <option value="3-6 meses">3-6 meses</option>
          <option value="6-12 meses">6-12 meses</option>
          <option value="12-18 meses">12-18 meses</option>
          <option value="18-24 meses">18-24 meses</option>
          <option value="2-3 años">2-3 años</option>
        </select>

        {/* Origen */}
        <select
          value={origin}
          onChange={(e) => setOrigin(e.target.value)}
          className="p-2 rounded-lg bg-gray-100 dark:bg-gray-700"
        >
          <option value="">Todos los orígenes</option>
          <option value="Comprado">Comprado</option>
          <option value="Regalado">Regalado</option>
          <option value="Prestado">Prestado</option>
        </select>

        {/* Orden */}
        <select
          value={order}
          onChange={(e) => setOrder(e.target.value)}
          className="p-2 rounded-lg bg-gray-100 dark:bg-gray-700"
        >
          <option value="nombre">Ordenar por nombre</option>
          <option value="talla">Ordenar por talla</option>
          <option value="temporada">Ordenar por temporada</option>
        </select>
      </div>

      {/* Listado */}
      {loading ? (
        <p className="text-center">Cargando...</p>
      ) : filtered.length === 0 ? (
        <p className="text-center text-gray-500">
          No hay ítems que coincidan con los filtros.
        </p>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {filtered.map((item) => (
            <ItemCard key={item.id} item={item} />
          ))}
        </div>
      )}
    </div>
  );
}