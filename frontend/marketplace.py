
from __future__ import annotations

from typing import Any, Dict, List

from api_client import (
    get_gigs,
    create_gig,
    create_order,
    get_buyer_orders,
    get_seller_orders,
    update_order_status,
)


class Marketplace:

    # -------------------------------
    # GIG OPERATIONS
    # -------------------------------

    def list_gigs(self) -> List[Dict[str, Any]]:
        return get_gigs()

    def add_gig(
        self,
        seller_id: int,
        title: str,
        description: str,
        category: str,
        price: float
    ) -> Dict[str, Any]:

        payload = {
            "sellerId": seller_id,
            "title": title,
            "description": description,
            "category": category,
            "price": price,
        }

        return create_gig(payload)

    # -------------------------------
    # ORDER OPERATIONS
    # -------------------------------

    def place_order(
        self,
        gig_id: int,
        buyer_id: int
    ) -> Dict[str, Any]:

        return create_order(gig_id, buyer_id)

    def buyer_orders(
        self,
        buyer_id: int
    ) -> List[Dict[str, Any]]:

        return get_buyer_orders(buyer_id)

    def seller_orders(
        self,
        seller_id: int
    ) -> List[Dict[str, Any]]:

        return get_seller_orders(seller_id)

    def update_status(
        self,
        order_id: int,
        seller_id: int,
        status: str
    ) -> Dict[str, Any]:

        return update_order_status(
            order_id,
            seller_id,
            status
        )

    # -------------------------------
    # CONSOLE DISPLAY
    # -------------------------------

    def show_gigs(self) -> None:

        gigs = self.list_gigs()

        if not gigs:
            print("No gigs available.")
            return

        for gig in gigs:
            print(
                f"#{gig.get('id')} - "
                f"{gig.get('title')} "
                f"({gig.get('category')}) "
                f"- ${gig.get('price')}"
            )

            print(f"  Seller: {gig.get('sellerId')}")
            print(f"  {gig.get('description', '')}")


if __name__ == "__main__":
    Marketplace().show_gigs()
