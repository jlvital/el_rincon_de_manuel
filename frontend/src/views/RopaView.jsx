import SubcategoryCard from "@/components/cards/SubcategoryCard";
import { useCategories } from "@/api/queries";
import { useSubcategories } from "@/api/queries";

export default function RopaView({ onEditItem }) {
  // 1️⃣ Obtener todas las categorías
  const { data: categories = [] } = useCategories();

  // 2️⃣ Encontrar la categoría "Ropa"
  const ropaCategory = categories.find((c) => c.nombre.toLowerCase() === "ropa");
  const ropaCategoryId = ropaCategory?.id;

  // 3️⃣ Cargar subcategorías dinámicas de la categoría "Ropa"
  const { data: backendSubs = [] } = useSubcategories(ropaCategoryId);

  // 4️⃣ Subcategorías fijas
  const fixedSubcategories = [
    { nombre: "Bodies", icon: "👕" },
    { nombre: "Camisetas", icon: "👚" },
    { nombre: "Pantalones", icon: "👖" },
    { nombre: "Conjuntos", icon: "🧵" },
    { nombre: "Pijamas", icon: "🛌" },
    { nombre: "Polainas", icon: "🦵" },
  ];

  // 5️⃣ Filtrar dinámicas que no estén en las fijas
  const dynamicSubcategories = backendSubs.filter(
    (s) => !fixedSubcategories.some((f) => f.nombre === s.nombre)
  );

  // 6️⃣ Combinar y ordenar
  const allSubcategories = [
    ...fixedSubcategories,
    ...dynamicSubcategories.map((s) => ({
      id: s.id,
      nombre: s.nombre,
      icon: s.icon || "📦",
      count: s.count ?? 0,
      seasonStats: s.seasonStats ?? {},
    })),
  ].sort((a, b) => a.nombre.localeCompare(b.nombre));

  // === Handlers ===
  const handleAddItem = (subcategory) => onEditItem(null, subcategory);
  const handleViewAll = (subcategory) => (window.location.href = `/subcategory/${subcategory.id}`);
  const handleViewSeason = (subcategory, season) =>
    (window.location.href = `/subcategory/${subcategory.id}?season=${season}`);

  return (
    <div className="p-4 max-w-6xl mx-auto">
      <h1 className="text-2xl font-semibold mb-6">Ropa</h1>
      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 xl:grid-cols-5 gap-4">
        {allSubcategories.map((sub) => (
          <SubcategoryCard
            key={sub.id || sub.nombre}
            subcategory={sub}
            count={sub.count ?? 0}
            seasonStats={sub.seasonStats ?? {}}
            onAddItem={handleAddItem}
            onViewAll={handleViewAll}
            onViewSeason={handleViewSeason}
          />
        ))}
      </div>
    </div>
  );
}