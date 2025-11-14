import os
from datetime import date

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.auth import hash_password
from app.models.expense import ExpenseRecord
from app.models.farm import Farm
from app.models.crop import CropRecord
from app.models.livestock import LivestockRecord
from app.models.sale import SaleRecord
from app.models.user import User

DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql://agrico:agrico123@127.0.0.1:5433/agrico"
)
engine = create_engine(DATABASE_URL)


def seed() -> None:
    with Session(bind=engine) as db:
        farmer = User(
            email="farmer@agrico.rw",
            full_name="Aline Uwimana",
            hashed_password=hash_password("password123"),
            role="farmer",
        )
        manager = User(
            email="manager@agrico.rw",
            full_name="Coop Manager",
            hashed_password=hash_password("password123"),
            role="manager",
        )
        db.add_all([farmer, manager])
        db.commit()

        farm = Farm(
            name="Ferme Nyabihu",
            location="Nyabihu District",
            area_size_ha=2.5,
            owner_id=farmer.id,
        )
        db.add(farm)
        db.commit()

        crop = CropRecord(
            farm_id=farm.id,
            crop_name="Maïs",
            planting_date=date(2024, 3, 1),
            harvest_date=date(2024, 7, 15),
            yield_kg=1500,
        )
        livestock = LivestockRecord(
            farm_id=farm.id,
            animal_type="Vache laitière",
            health_status="Bonne",
            vaccination_date=date(2024, 5, 10),
            production=12.5,
        )
        sale = SaleRecord(
            farm_id=farm.id,
            item="Lait",
            quantity=300,
            amount=450000,
            customer="Marché local",
            sale_date=date(2024, 8, 20),
        )
        expense = ExpenseRecord(
            farm_id=farm.id,
            category="Engrais",
            description="Achat engrais organique",
            amount=120000,
            expense_date=date(2024, 3, 5),
        )
        db.add_all([crop, livestock, sale, expense])
        db.commit()


if __name__ == "__main__":
    seed()
    print("Données de démonstration insérées.")
