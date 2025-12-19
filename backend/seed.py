# ============================================================
# IMPORTS
# ============================================================

import asyncio

from sqlalchemy import select

from database import SessionLocal, init_db

# ⚠️ IMPORTANTE:
# Estos imports son necesarios para que SQLAlchemy registre
# TODOS los modelos y relaciones antes de create_all()
from modules.categories.model import Category
from modules.items.model import ClothesInfo, Item
from modules.subcategories.model import Subcategory, SubcategoryCount

from utils.validators import normalize_subcategory_name


# ============================================================
# Datos iniciales predefinidos
# ============================================================

CATEGORIES = {
    "Ropa": [
        "Bodies",
        "Camisetas",
        "Conjuntos",
        "Pantalones",
        "Pijamas",
        "Polainas",
    ],
    "Accesorios": [
        "Biberones",
        "Chupetes",
        "Juguetes",
        "Mordedores",
        "Muselinas",
        "Sábanas",
    ],
    "Equipamiento": [
        "Bañera",
        "Cambiador",
        "Carro",
        "Cuna",
        "Silla coche",
        "Trona",
    ],
}

# ============================================================
# Seeder principal
# ============================================================

async def seed() -> None:
    """
    Inicializa categorías, subcategorías y contadores.
    El script es idempotente: puede ejecutarse varias veces
    sin duplicar datos.
    """
    await init_db()

    async with SessionLocal() as db:
        for category_name, subcategories in CATEGORIES.items():

            # Categoría
            result = await db.execute(
                select(Category).where(Category.name == category_name)
            )
            category = result.scalar_one_or_none()

            if not category:
                category = Category(name=category_name)
                db.add(category)
                await db.commit()
                await db.refresh(category)

            # Subcategorías
            for subcat_name in subcategories:
                normalized_name = normalize_subcategory_name(subcat_name)

                result = await db.execute(
                    select(Subcategory).where(Subcategory.name == normalized_name)
                )
                subcategory = result.scalar_one_or_none()

                if not subcategory:
                    subcategory = Subcategory(
                        name=normalized_name,
                        category_id=category.id,
                        is_custom=False,
                    )
                    db.add(subcategory)
                    await db.flush()

                    db.add(
                        SubcategoryCount(
                            subcategory_id=subcategory.id,
                            count=0,
                        )
                    )
                else:

                    result = await db.execute(
                        select(SubcategoryCount).where(
                            SubcategoryCount.subcategory_id == subcategory.id
                        )
                    )
                    count = result.scalar_one_or_none()

                    if not count:
                        db.add(
                            SubcategoryCount(
                                subcategory_id=subcategory.id,
                                count=0,
                            )
                        )

            await db.commit()


# ============================================================
# Entry point
# ============================================================

if __name__ == "__main__":
    asyncio.run(seed())
