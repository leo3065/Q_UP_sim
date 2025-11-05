import dataclasses
import enum

from typing import Optional

class SkillSlot(enum.Enum):
    NORTH = 1
    NORTHEAST = 2
    SOUTHEAST = 3
    SOUTH = 4
    SOUTHWEST = 5
    NORTHWEST = 6

@dataclasses.dataclass
class SkillUpgradeData:
    description: str
    depend_slot: Optional[SkillSlot] = None

@dataclasses.dataclass
class SkillData:
    name: str
    display_name: str
    base_activation_stock: int
    is_flexible: bool
    is_upgradable: bool
    upgrades: dict[SkillSlot, SkillUpgradeData] = dataclasses.field(default_factory=dict)

    def get_activation_stock(self) -> int:
        return self.base_activation_stock

class SkillState:
    def __init__(self, skill_data: SkillData):
        self.skill_data = skill_data
        self.upgraded_slots: set[SkillSlot] = set()
        self.activation_stock = skill_data.get_activation_stock()
    
    def refresh_state(self) -> None:
        self.activation_stock = self.skill_data.get_activation_stock()

    def can_activate(self) -> bool:
        return self.activation_stock > 0

    def activate(self) -> None:
        if self.can_activate():
            self.activation_stock -= 1

@dataclasses.dataclass
class SkillBoardConfig:
    skills: dict[int, SkillState] = dataclasses.field(default_factory=dict)

class SkillBoardState:
    def __init__(self, config: SkillBoardConfig):
        self.config = config
