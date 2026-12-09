"""Curated sample catalog for the storefront demo."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Product:
    id: str
    name: str
    category: str
    price_cents: int
    tagline: str
    description: str
    image: str
    badge: str = ""
    variants: tuple[str, ...] = ()
    in_stock: bool = True


CATEGORIES = ("All", "Ceramics", "Bath", "Home", "Accessories")

PRODUCTS = (
    Product(
        "stoneware-cup", "Stoneware cup", "Ceramics", 3200,
        "A little ritual, made daily.",
        "A hand-finished stoneware cup with a softly rounded handle and a calm, satin glaze. Each piece has its own subtle variations.",
        "stoneware-cup.svg",
    ),
    Product(
        "stillwater-wash", "Stillwater hand wash", "Bath", 2600,
        "A softer start to the day.",
        "A gentle everyday hand wash with a fresh, botanical scent, housed in a refill-friendly amber glass bottle.",
        "stillwater-wash.svg",
    ),
    Product(
        "slow-burn-candle", "Slow Burn candle", "Home", 3800,
        "Warm light, unhurried evenings.",
        "A clean-burning candle poured into a reusable ceramic vessel, with notes of cedar, fig leaf, and a little smoke.",
        "slow-burn-candle.svg",
    ),
    Product(
        "loom-bath-towel", "Loom bath towel", "Bath", 4800,
        "A softer landing after a long day.",
        "Woven from absorbent organic cotton, this generous bath towel gets softer with every wash and is finished with a simple woven edge.",
        "loom-bath-towel.svg",
    ),
    Product(
        "form-vase", "Form bud vase", "Ceramics", 6400,
        "A quiet place for something green.",
        "A sculptural, small-batch ceramic vase with a tactile matte finish. Just right for a single stem or a few clipped branches.",
        "form-vase.svg",
    ),
    Product(
        "everyday-tote", "Everyday market tote", "Accessories", 2800,
        "Room for the everyday and then some.",
        "A sturdy, lightweight cotton canvas tote with a broad base, reinforced handles, and an inside pocket for the little things.",
        "everyday-tote.svg",
    ),
)


def product_by_id(product_id: str) -> Product | None:
    return next((product for product in PRODUCTS if product.id == product_id), None)


def format_price(price_cents: int) -> str:
    return f"${price_cents // 100:,}.{price_cents % 100:02d}"
