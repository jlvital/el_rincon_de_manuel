// src/App.jsx
import { useState } from "react";
import {
  Routes,
  Route,
  Navigate,
  useLocation,
  useNavigate,
} from "react-router-dom";

import { Tabs, TabsList, TabsTrigger, TabsContent } from "@/components/ui/tabs";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";

import Layout from "@/components/layout/Layout";

import RopaView from "@/views/RopaView";
import AccesoriosView from "@/views/AccesoriosView";
import EquipamientoView from "@/views/EquipamientoView";
import SubcategoryItemsView from "@/views/SubcategoryItemsView";

import ItemForm from "@/components/forms/ItemForm";
import NewSubcategoryModal from "@/components/forms/NewSubcategoryModal";

// React Query hooks
import { useCategoriesWithSubcategories } from "@/api/queries/categories/useCategoriesWithSubcategories";
import { useItemsWithFilters } from "@/api/queries/items/useItemsWithFilters";

const CATEGORY_KEYS = {
  ROPA: "ropa",
  ACCESORIOS: "accesorios",
  EQUIPAMIENTO: "equipamiento",
};

export default function App() {
  const location = useLocation();
  const navigate = useNavigate();

  // ============================
  // Categoría activa (derivada de la URL)
  // ============================

  const activeCategory = (() => {
    if (location.pathname.startsWith("/accesorios"))
      return CATEGORY_KEYS.ACCESORIOS;
    if (location.pathname.startsWith("/equipamiento"))
      return CATEGORY_KEYS.EQUIPAMIENTO;
    return CATEGORY_KEYS.ROPA;
  })();

  // ============================
  // Estado UI
  // ============================

  const [dialogOpen, setDialogOpen] = useState(false);
  const [subcategoryModalOpen, setSubcategoryModalOpen] = useState(false);
  const [editingItem, setEditingItem] = useState(null);

  // ============================
  // React Query
  // ============================

  const { data: categoriesData, refetch: refetchCategories } =
    useCategoriesWithSubcategories();

  const { refetch: refetchItems } = useItemsWithFilters({
    category: activeCategory,
  });

  const subcategories = categoriesData || {};

  // ============================
  // Handlers ItemForm
  // ============================

  const handleFormSuccess = () => {
    setDialogOpen(false);
    setEditingItem(null);

    refetchItems();
    refetchCategories();
  };

  const handleCancel = () => {
    setDialogOpen(false);
    setEditingItem(null);
  };

  // ============================
  // Subcategorías
  // ============================

  const handleAddNewSubcategory = () => {
    setSubcategoryModalOpen(true);
  };

  const handleSubcategoryCreated = async () => {
    await refetchCategories();
    setSubcategoryModalOpen(false);
  };

  // ============================
  // Diálogos
  // ============================

  const openCreateDialog = () => {
    setEditingItem(null);
    setDialogOpen(true);
  };

  const openEditDialog = (item) => {
    setEditingItem(item);
    setDialogOpen(true);
  };

  // ============================
  // Render dinámico de vistas
  // ============================

  const views = {
    [CATEGORY_KEYS.ROPA]: RopaView,
    [CATEGORY_KEYS.ACCESORIOS]: AccesoriosView,
    [CATEGORY_KEYS.EQUIPAMIENTO]: EquipamientoView,
  };

  const ActiveView = views[activeCategory];

  return (
    <Layout>
      <Routes>
        <Route
          path="/"
          element={
            <>
              <Tabs
                value={activeCategory}
                onValueChange={(value) => {
                  if (value === CATEGORY_KEYS.ROPA) navigate("/");
                  else navigate(`/${value}`);
                }}
                className="w-full"
              >
                <TabsList className="grid grid-cols-3 mb-6">
                  <TabsTrigger value={CATEGORY_KEYS.ROPA}>Ropa</TabsTrigger>
                  <TabsTrigger value={CATEGORY_KEYS.ACCESORIOS}>
                    Accesorios
                  </TabsTrigger>
                  <TabsTrigger value={CATEGORY_KEYS.EQUIPAMIENTO}>
                    Equipamiento
                  </TabsTrigger>
                </TabsList>

                <div className="flex justify-end mb-4">
                  <Button onClick={openCreateDialog}>Añadir Ítem</Button>
                </div>

                <TabsContent value={activeCategory}>
                  {ActiveView ? (
                    <ActiveView
                      category={activeCategory}
                      subcategories={subcategories[activeCategory] || []}
                      onEditItem={openEditDialog}
                    />
                  ) : null}
                </TabsContent>
              </Tabs>

              {/* Diálogo principal con formulario */}
              <Dialog open={dialogOpen} onOpenChange={setDialogOpen}>
                <DialogContent className="max-w-lg">
                  <DialogHeader>
                    <DialogTitle>
                      {editingItem ? "Editar Ítem" : "Nuevo Ítem"}
                    </DialogTitle>
                  </DialogHeader>

                  <ItemForm
                    itemToEdit={editingItem}
                    activeCategory={activeCategory}
                    onSuccess={handleFormSuccess}
                    onCancel={handleCancel}
                    onAddNewSubcategory={handleAddNewSubcategory}
                    subcategories={subcategories[activeCategory] || []}
                  />
                </DialogContent>
              </Dialog>

              {/* Modal para crear subcategorías */}
              <NewSubcategoryModal
                open={subcategoryModalOpen}
                onClose={() => setSubcategoryModalOpen(false)}
                onCreate={handleSubcategoryCreated}
                category={activeCategory}
              />
            </>
          }
        />

        <Route path="/ropa" element={<Navigate to="/" replace />} />
        <Route path="/accesorios" element={<Navigate to="/" replace />} />
        <Route path="/equipamiento" element={<Navigate to="/" replace />} />

        <Route
          path="/subcategory/:subcategoryId"
          element={<SubcategoryItemsView />}
        />
      </Routes>
    </Layout>
  );
}
