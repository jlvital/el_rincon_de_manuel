import * as React from "react";
import { useState, useEffect } from "react";
import { Dialog, DialogContent, DialogHeader, DialogFooter, DialogTitle, DialogDescription, DialogClose } from "@/components/ui/dialog";
import { Label } from "@/components/ui/label";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { toast } from "@/components/notifications/SonnerToaster.jsx";
import { useSubcategoryMutations } from "@/api/queries/subcategories/useSubcategoryMutations";

const NewSubcategoryModal = React.forwardRef(({ open = false, onClose = () => {}, onCreate = async () => {}, category_id }, ref) => {
  const [name, setName] = useState("");
  const { createSubcategory } = useSubcategoryMutations(category_id);

  useEffect(() => {
    if (!open) setName("");
  }, [open]);

  const handleCreate = async () => {
    const trimmed = (name || "").trim();
    if (!trimmed) return toast.error("El nombre de la subcategoría no puede estar vacío");

    try {
      const newSubcat = await createSubcategory.mutateAsync({ name: trimmed });
      toast.success(`Subcategoría "${trimmed}" creada`);
      await onCreate(trimmed, newSubcat.id);
      setName("");
      onClose();
    } catch (err) {
      const status = err?.response?.status;
      if (status === 409) toast.error("Esa subcategoría ya existe. Elige otro nombre.");
      else toast.error("No se pudo crear la subcategoría");
    }
  };

  return (
    <Dialog open={open} onOpenChange={(val) => { if (!val) onClose(); }}>
      <DialogContent ref={ref} className="max-w-md">
        <DialogHeader>
          <DialogTitle>Nueva subcategoría</DialogTitle>
          <DialogDescription>Crea una nueva subcategoría para la categoría seleccionada.</DialogDescription>
        </DialogHeader>

        <div className="mt-4 space-y-4">
          <div>
            <Label htmlFor="subcategory-name">Nombre de la subcategoría</Label>
            <Input
              id="subcategory-name"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="Ej: Sombreros"
              autoFocus
            />
          </div>

          <DialogFooter className="mt-2 flex justify-end gap-3">
            <Button variant="outline" onClick={() => { setName(""); onClose(); }} disabled={createSubcategory.isLoading}>
              Cancelar
            </Button>
            <Button onClick={handleCreate} disabled={createSubcategory.isLoading}>
              {createSubcategory.isLoading ? "Creando..." : "Crear"}
            </Button>
          </DialogFooter>
        </div>

        <DialogClose className="absolute top-3 right-3 text-gray-500 hover:text-gray-800 dark:hover:text-white">✕</DialogClose>
      </DialogContent>
    </Dialog>
  );
});

NewSubcategoryModal.displayName = "NewSubcategoryModal";
export default NewSubcategoryModal;
