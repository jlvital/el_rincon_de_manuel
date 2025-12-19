import SubcategoryCard from "@/components/cards/SubcategoryCard";
import { useCategories, useSubcategories } from "@/api/queries";

export default function EquipamientoView({ onEditItem }) {
  const { data: categories = [] } = useCategories();
  const equipamientoCategory = categories.find(c => c.nombre.toLowerCase() === "equipamiento");
  const equipamientoCategoryId = equipamientoCategory?.id;
  const { data: backendSubs = [] } = useSubcategories(equipamientoCategoryId);

  const fixedSubcategories = [
    { nombre: "Cuna", icon: "🛏️" },
    { nombre: "Trona", icon: "🪑" },
    { nombre: "Silla coche", icon: "🚗" },
    { nombre: "Carro", icon: "🛒" },
    { nombre: "Cambiador", icon: "🔄" },
    { nombre: "Bañera", icon: "🛁" }
  ];

  const dynamicSubcategories = backendSubs.filter(
    (s) => !fixedSubcategories.some((f) => f.nombre === s.nombre)
  );

  const allSubcategories = [
    ...fixedSubcategories,
    ...dynamicSubcategories.map((s) => ({
      id: s.id,
      nombre: s.nombre,
      icon: s.icon || "📦",
      count: s.count ?? 0,
      seasonStats: s.seasonStats ?? {},
    }))
  ].sort((a, b) => a.nombre.localeCompare(b.nombre));

  const handleAddItem = (subcategory) => onEditItem(null, subcategory);
  const handleViewAll = (subcategory) => window.location.href = `/subcategory/${subcategory.id}`;
  const handleViewSeason = (subcategory, season) => window.location.href = `/subcategory/${subcategory.id}?season=${season}`;

  return (
    <div className="p-4 max-w-6xl mx-auto">
      <h1 className="text-2xl font-semibold mb-6">Equipamiento</h1>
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