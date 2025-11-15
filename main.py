from typing import Final
from dataclasses import dataclass


@dataclass(frozen=True)
class CoffeeOrder:
    base: str
    size: str
    milk: str = "none"
    syrups: tuple[str, ...] = ()
    sugar: int = 0
    iced: bool = False
    price: float = 0.0
    description: str = ""

    def __str__(self) -> str:
        if self.description:
            return self.description
        return f"{self.size} {self.base} - {self.price:.2f} руб"


class CoffeeOrderBuilder:
    """Builder для создания заказа кофе.
    
    Правила и ограничения:
    - Обязательные поля: base и size (должны быть установлены перед build())
    - Сахар: от 0 до 5 чайных ложек
    - Сиропы: максимум 4, дубликаты игнорируются
    - Цена рассчитывается: (базовая_цена + молоко + сиропы + лед) * множитель_размера
    - Билдер можно переиспользовать для создания новых заказов
    """
    BASE_PRICES: Final[dict[str, float]] = {
        "espresso": 200.0,
        "americano": 250.0,
        "latte": 300.0,
        "cappuccino": 320.0,
    }

    SIZE_MULTIPLIERS: Final[dict[str, float]] = {
        "small": 1.0,
        "medium": 1.2,
        "large": 1.4,
    }

    MILK_PRICES: Final[dict[str, float]] = {
        "none": 0.0,
        "whole": 30.0,
        "skim": 30.0,
        "oat": 60.0,
        "soy": 50.0,
    }

    SYRUP_PRICE: Final[float] = 40.0
    ICED_PRICE: Final[float] = 0.2
    MAX_SUGAR: Final[int] = 5
    MAX_SYRUPS: Final[int] = 4

    VALID_BASES: Final[set[str]] = {"espresso", "americano", "latte", "cappuccino"}
    VALID_SIZES: Final[set[str]] = {"small", "medium", "large"}
    VALID_MILKS: Final[set[str]] = {"none", "whole", "skim", "oat", "soy"}

    def __init__(self):
        self._base: str | None = None
        self._size: str | None = None
        self._milk: str = "none"
        self._syrups: list[str] = []
        self._sugar: int = 0
        self._iced: bool = False

    def set_base(self, base: str) -> "CoffeeOrderBuilder":
        if base not in self.VALID_BASES:
            raise ValueError(f"Invalid base: {base}")
        self._base = base
        return self

    def set_size(self, size: str) -> "CoffeeOrderBuilder":
        if size not in self.VALID_SIZES:
            raise ValueError(f"Invalid size: {size}")
        self._size = size
        return self

    def set_milk(self, milk: str) -> "CoffeeOrderBuilder":
        if milk not in self.VALID_MILKS:
            raise ValueError(f"Invalid milk: {milk}")
        self._milk = milk
        return self

    def add_syrup(self, name: str) -> "CoffeeOrderBuilder":
        if len(self._syrups) >= self.MAX_SYRUPS:
            raise ValueError(f"Maximum {self.MAX_SYRUPS} syrups allowed")
        if name not in self._syrups:
            self._syrups.append(name)
        return self

    def set_sugar(self, teaspoons: int) -> "CoffeeOrderBuilder":
        if not (0 <= teaspoons <= self.MAX_SUGAR):
            raise ValueError(f"Sugar must be between 0 and {self.MAX_SUGAR}")
        self._sugar = teaspoons
        return self

    def set_iced(self, iced: bool = True) -> "CoffeeOrderBuilder":
        self._iced = iced
        return self

    def clear_extras(self) -> "CoffeeOrderBuilder":
        self._milk = "none"
        self._syrups.clear()
        self._sugar = 0
        self._iced = False
        return self

    def _calculate_price(self) -> float:
        if self._base is None or self._size is None:
            return 0.0

        base_price = self.BASE_PRICES[self._base]
        size_multiplier = self.SIZE_MULTIPLIERS[self._size]
        milk_price = self.MILK_PRICES[self._milk]
        syrup_price = len(self._syrups) * self.SYRUP_PRICE
        iced_price = self.ICED_PRICE if self._iced else 0.0

        price = (base_price + milk_price + syrup_price + iced_price) * size_multiplier
        return round(price, 2)

    def _build_description(self) -> str:
        if self._base is None or self._size is None:
            return ""

        parts = [self._size, self._base]

        if self._milk != "none":
            parts.append(f"with {self._milk} milk")

        if self._syrups:
            syrup_list = "+".join(self._syrups)
            parts.append(f"+{syrup_list}")

        if self._iced:
            parts.append("(iced)")

        if self._sugar > 0:
            parts.append(f"{self._sugar} tsp sugar")

        return " ".join(parts)

    def build(self) -> CoffeeOrder:
        if self._base is None:
            raise ValueError("Base is required")
        if self._size is None:
            raise ValueError("Size is required")

        price = self._calculate_price()
        description = self._build_description()

        return CoffeeOrder(
            base=self._base,
            size=self._size,
            milk=self._milk,
            syrups=tuple(self._syrups),
            sugar=self._sugar,
            iced=self._iced,
            price=price,
            description=description,
        )


if __name__ == "__main__":
    builder = CoffeeOrderBuilder()

    order1 = (
        builder.set_base("latte")
        .set_size("medium")
        .set_milk("oat")
        .add_syrup("vanilla")
        .add_syrup("caramel")
        .set_sugar(2)
        .set_iced(True)
        .build()
    )

    assert isinstance(order1, CoffeeOrder)
    assert order1.base == "latte"
    assert order1.size == "medium"
    assert order1.milk == "oat"
    assert len(order1.syrups) == 2
    assert "vanilla" in order1.syrups
    assert "caramel" in order1.syrups
    assert order1.sugar == 2
    assert order1.iced is True
    assert order1.price > 0
    assert order1.description != ""

    order1_price = order1.price
    order1_description = order1.description

    order2 = (
        builder.set_base("espresso")
        .set_size("small")
        .set_milk("whole")
        .add_syrup("hazelnut")
        .set_sugar(1)
        .set_iced(False)
        .build()
    )

    assert isinstance(order2, CoffeeOrder)
    assert order2.base == "espresso"
    assert order2.size == "small"
    assert order2.milk == "whole"
    assert len(order2.syrups) == 3
    assert "hazelnut" in order2.syrups
    assert order2.sugar == 1
    assert order2.iced is False
    assert order2.price > 0
    assert order2.price != order1_price
    assert order2.description != order1_description

    assert order1.price == order1_price
    assert order1.description == order1_description

    builder3 = CoffeeOrderBuilder()
    try:
        builder3.set_size("medium").build()
        assert False, "Should raise ValueError for missing base"
    except ValueError:
        pass

    builder4 = CoffeeOrderBuilder()
    try:
        builder4.set_base("latte").build()
        assert False, "Should raise ValueError for missing size"
    except ValueError:
        pass

    builder5 = CoffeeOrderBuilder()
    try:
        builder5.set_base("latte").set_size("medium").set_sugar(6).build()
        assert False, "Should raise ValueError for sugar > 5"
    except ValueError:
        pass

    builder6 = CoffeeOrderBuilder()
    try:
        builder6.set_base("latte").set_size("medium").add_syrup("a").add_syrup("b").add_syrup("c").add_syrup("d").add_syrup("e").build()
        assert False, "Should raise ValueError for more than 4 syrups"
    except ValueError:
        pass

    builder7 = CoffeeOrderBuilder()
    order7 = (
        builder7.set_base("americano")
        .set_size("large")
        .add_syrup("vanilla")
        .add_syrup("vanilla")
        .build()
    )
    assert len(order7.syrups) == 1
    assert "vanilla" in order7.syrups
    price_with_one_syrup = order7.price

    builder8 = CoffeeOrderBuilder()
    order8 = (
        builder8.set_base("americano")
        .set_size("large")
        .add_syrup("vanilla")
        .build()
    )
    assert order8.price == price_with_one_syrup

    builder9 = CoffeeOrderBuilder()
    order9_hot = (
        builder9.set_base("cappuccino")
        .set_size("medium")
        .build()
    )
    price_hot = order9_hot.price

    builder10 = CoffeeOrderBuilder()
    order10_iced = (
        builder10.set_base("cappuccino")
        .set_size("medium")
        .set_iced(True)
        .build()
    )
    price_iced = order10_iced.price
    assert price_iced > price_hot
    assert abs(price_iced - price_hot - 0.2 * 1.2) < 0.01

    builder11 = CoffeeOrderBuilder()
    order11 = (
        builder11.set_base("espresso")
        .set_size("small")
        .build()
    )
    assert order11.milk == "none"
    assert order11.sugar == 0
    assert order11.iced is False
    assert len(order11.syrups) == 0
    assert "none" not in order11.description.lower()
    assert "sugar" not in order11.description.lower()
    assert "iced" not in order11.description.lower()

    print("All tests passed!")

