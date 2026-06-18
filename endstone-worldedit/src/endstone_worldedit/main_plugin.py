import json
import time
import math
import functools
import warnings

warnings.filterwarnings("ignore", category=FutureWarning)

from endstone.plugin import Plugin
from endstone.command import Command, CommandSender
from endstone import Player
from endstone.event import event_handler, BlockBreakEvent, PlayerInteractEvent, PlayerChatEvent
from endstone.inventory import ItemStack
from endstone.nbt import CompoundTag, StringTag


class Colors:
    PRIMARY = "§6"
    SECONDARY = "§e"
    SUCCESS = "§a"
    ERROR = "§c"
    INFO = "§b"
    HIGHLIGHT = "§d"
    DIM = "§7"
    SOFT = "§3"
    BOLD = "§l"
    RESET = "§r"

    @classmethod
    def success(cls, text): return f"{cls.SUCCESS}{cls.BOLD}{text}{cls.RESET}"

    @classmethod
    def error(cls, text): return f"{cls.ERROR}{cls.BOLD}{text}{cls.RESET}"

    @classmethod
    def info(cls, text): return f"{cls.INFO}{cls.BOLD}{text}{cls.RESET}"

    @classmethod
    def primary(cls, text): return f"{cls.PRIMARY}{cls.BOLD}{text}{cls.RESET}"

    @classmethod
    def dim(cls, text): return f"{cls.DIM}{text}{cls.RESET}"

    @classmethod
    def command(cls, cmd): return f"{cls.INFO}{cls.BOLD}{cmd}{cls.RESET}"

    @classmethod
    def block(cls, name): return f"{cls.SECONDARY}{cls.BOLD}{name}{cls.RESET}"

    @classmethod
    def coord(cls, x, y, z): return f"{cls.SOFT}{cls.BOLD}({x}, {y}, {z}){cls.RESET}"


MAX_REGION_BLOCKS = 18000

FORBIDDEN_BLOCKS = {
    "minecraft:lava", "minecraft:flowing_lava", "minecraft:water", "minecraft:flowing_water",
    "minecraft:sand", "minecraft:red_sand", "minecraft:gravel", "minecraft:anvil",
    "minecraft:cactus", "minecraft:sugar_cane", "minecraft:bamboo", "minecraft:tnt",
    "minecraft:dragon_egg", "minecraft:fire", "minecraft:soul_fire", "minecraft:command_block",
    "minecraft:spawner", "minecraft:beacon",
}

FORBIDDEN_SYNONYMS = {
    "lava": "minecraft:lava", "water": "minecraft:water", "sand": "minecraft:sand",
    "gravel": "minecraft:gravel", "cactus": "minecraft:cactus", "tnt": "minecraft:tnt",
}

COMMANDS_WITHOUT_SLASH = {
    "wand": "wand", "set": "set", "undo": "undo",
    "show": "show", "copy": "copy", "cut": "cut", "paste": "paste",
    "id": "id",
}

WE_ITEMS = [
    {"nbt": "worldedit_undo", "type": "minecraft:wooden_sword", "name": "§l§c/undo",
     "lore": ["§7Отменяет последнее действие"]},
    {"nbt": "worldedit_wand", "type": "minecraft:wooden_axe", "name": "§l§f/wand",
     "lore": ["§7ЛКМ - точка 1", "§7ПКМ - точка 2"]},
    {"nbt": "worldedit_copy", "type": "minecraft:wooden_shovel", "name": "§l§b/copy",
     "lore": ["§7Копирует выделенный регион"]},
    {"nbt": "worldedit_paste", "type": "minecraft:wooden_hoe", "name": "§l§a/paste",
     "lore": ["§7Вставляет скопированный регион"]},
    {"nbt": "worldedit_cut", "type": "minecraft:wooden_pickaxe", "name": "§l§6/cut",
     "lore": ["§7Вырезает выделенный регион"]},
    {"nbt": "worldedit_show", "type": "minecraft:ender_eye", "name": "§l§d/show", "lore": ["§7ПКМ - показать регион"]},
]

BLOCKS_LIST = [
    "air", "stone", "grass_block", "dirt", "cobblestone", "oak_planks",
    "bedrock", "sand", "gravel", "gold_ore", "iron_ore", "coal_ore",
    "oak_log", "spruce_log", "birch_log", "jungle_log",
    "glass", "lapis_ore", "diamond_ore", "redstone_ore", "emerald_ore",
    "ice", "snow", "clay", "pumpkin", "netherrack", "soul_sand",
    "glowstone", "stone_bricks", "mossy_stone_bricks", "cracked_stone_bricks",
    "bricks", "bookshelf", "obsidian", "diamond_block", "gold_block",
    "iron_block", "emerald_block", "lapis_block", "redstone_block",
    "coal_block", "netherite_block", "quartz_block", "smooth_quartz",
    "white_wool", "orange_wool", "magenta_wool", "light_blue_wool",
    "yellow_wool", "lime_wool", "pink_wool", "gray_wool",
    "light_gray_wool", "cyan_wool", "purple_wool", "blue_wool",
    "brown_wool", "green_wool", "red_wool", "black_wool",
    "white_concrete", "orange_concrete", "magenta_concrete",
    "light_blue_concrete", "yellow_concrete", "lime_concrete",
    "pink_concrete", "gray_concrete", "light_gray_concrete",
    "cyan_concrete", "purple_concrete", "blue_concrete",
    "brown_concrete", "green_concrete", "red_concrete", "black_concrete",
    "white_terracotta", "orange_terracotta", "magenta_terracotta",
    "light_blue_terracotta", "yellow_terracotta", "lime_terracotta",
    "pink_terracotta", "gray_terracotta", "light_gray_terracotta",
    "cyan_terracotta", "purple_terracotta", "blue_terracotta",
    "brown_terracotta", "green_terracotta", "red_terracotta", "black_terracotta",
    "oak_fence", "spruce_fence", "birch_fence", "jungle_fence",
    "dark_oak_fence", "acacia_fence", "nether_brick_fence",
    "oak_stairs", "spruce_stairs", "birch_stairs", "jungle_stairs",
    "stone_stairs", "brick_stairs", "stone_brick_stairs",
    "nether_brick_stairs", "quartz_stairs", "sandstone_stairs",
    "oak_slab", "spruce_slab", "birch_slab", "jungle_slab",
    "stone_slab", "cobblestone_slab", "stone_brick_slab",
    "brick_slab", "nether_brick_slab", "quartz_slab",
    "glass_pane", "white_stained_glass", "orange_stained_glass",
    "magenta_stained_glass", "light_blue_stained_glass",
    "yellow_stained_glass", "lime_stained_glass", "pink_stained_glass",
    "gray_stained_glass", "light_gray_stained_glass", "cyan_stained_glass",
    "purple_stained_glass", "blue_stained_glass", "brown_stained_glass",
    "green_stained_glass", "red_stained_glass", "black_stained_glass",
    "oak_door", "spruce_door", "birch_door", "jungle_door",
    "iron_door", "iron_trapdoor", "oak_trapdoor",
    "torch", "lantern", "soul_lantern", "campfire", "soul_campfire",
    "chest", "ender_chest", "crafting_table", "furnace", "anvil",
    "enchanting_table", "brewing_stand", "cauldron",
    "white_bed", "orange_bed", "magenta_bed", "light_blue_bed",
    "yellow_bed", "lime_bed", "pink_bed", "gray_bed",
    "light_gray_bed", "cyan_bed", "purple_bed", "blue_bed",
    "brown_bed", "green_bed", "red_bed", "black_bed",
]


def get_selection(player):
    if not hasattr(player, '_we_sel'):
        player._we_sel = type('Selection', (), {'pos1': None, 'pos2': None})()
    return player._we_sel


class WorldEditPlugin(Plugin):
    api_version = "0.5"

    history = {}
    clipboard = {}
    active_tasks = {}

    commands = {
        "wand": {"description": "Выдаёт все инструменты WorldEdit", "usages": ["/wand"],
                 "permissions": ["worldedit.wand"]},
        "set": {"description": "Заполняет регион блоками", "usages": ["/set <block: block>"],
                "permissions": ["worldedit.set"]},
        "undo": {"description": "Отменяет последнюю операцию", "usages": ["/undo"], "permissions": ["worldedit.undo"]},
        "show": {"description": "Показывает выделенный регион", "usages": ["/show"], "permissions": ["worldedit.show"]},
        "copy": {"description": "Копирует регион в буфер", "usages": ["/copy"], "permissions": ["worldedit.copy"]},
        "cut": {"description": "Вырезает регион в буфер", "usages": ["/cut"], "permissions": ["worldedit.cut"]},
        "paste": {"description": "Вставляет буфер", "usages": ["/paste"], "permissions": ["worldedit.paste"]},
        "id": {"description": "Список доступных блоков", "usages": ["/id"], "permissions": ["worldedit.wand"]},
    }

    permissions = {
        "worldedit.wand": {"default": False}, "worldedit.set": {"default": False},
        "worldedit.undo": {"default": False}, "worldedit.show": {"default": False},
        "worldedit.copy": {"default": False}, "worldedit.cut": {"default": False},
        "worldedit.paste": {"default": False}
    }

    def __init__(self):
        super().__init__()
        self.last_click_time = {}
        self.last_show_time = {}

    def check_op(self, sender: CommandSender) -> bool:
        if sender.is_op: return True
        if sender.has_permission("worldedit.wand"): return True
        for plugin in self.server.plugin_manager.plugins:
            if plugin.name == "StaffGUI":
                rank = plugin._get_rank(sender.name)
                if rank in ("stuff", "admin", "builder"): return True
                break
        sender.send_message("§cНет прав! Доступно: STUFF, Admin, Builder")
        return False

    def _has_item(self, player, nbt_tag):
        for slot in range(36):
            item = player.inventory.get_item(slot)
            if item and item.nbt and nbt_tag in item.nbt: return True
        return False

    def _give_all_we_items(self, player):
        for idx, data in enumerate(WE_ITEMS):
            if self._has_item(player, data["nbt"]): continue
            item = ItemStack(data["type"], 1)
            nbt = CompoundTag()
            nbt[data["nbt"]] = StringTag("true")
            nbt["enchantments"] = StringTag("efficiency 5")
            item.nbt = nbt
            meta = item.item_meta
            if meta:
                meta.display_name = data["name"]
                meta.lore = data.get("lore", [])
                item.set_item_meta(meta)
            player.inventory.set_item(idx, item)
        player.send_message("§aВсе инструменты WorldEdit выданы в быстрый доступ!")

    def _is_we_item(self, item):
        if item and item.nbt:
            for data in WE_ITEMS:
                if data["nbt"] in item.nbt: return True
        return False

    def _get_we_action(self, item):
        if not item or not item.nbt: return None
        nbt_to_action = {
            "worldedit_wand": None, "worldedit_undo": "undo", "worldedit_show": "show",
            "worldedit_copy": "copy", "worldedit_cut": "cut", "worldedit_paste": "paste",
        }
        for nbt_tag, action in nbt_to_action.items():
            if nbt_tag in item.nbt: return action
        return None

    def on_load(self):
        self.logger.info("WorldEdit loading...")

    def on_enable(self):
        self.logger.info("WorldEdit enabled!")
        self.register_events(self)

    def on_disable(self):
        for task_id in self.active_tasks.values():
            try:
                self.server.scheduler.cancel_task(task_id)
            except:
                pass
        self.active_tasks.clear()

    def on_command(self, sender: CommandSender, command: Command, args: list[str]) -> bool:
        if not self.check_op(sender): return False

        if command.name == "wand":
            if not isinstance(sender, Player): sender.send_message("§cТолько для игроков!"); return False
            self._give_all_we_items(sender)
            return True

        elif command.name == "id":
            forbidden = []
            allowed = []
            for block in BLOCKS_LIST:
                full_name = f"minecraft:{block}"
                if full_name in FORBIDDEN_BLOCKS:
                    forbidden.append(f"§c{block}")
                else:
                    allowed.append(f"§a{block}")
            sender.send_message(f"§aДоступные блоки ({len(allowed)}):")
            for i in range(0, len(allowed), 5):
                sender.send_message("§a" + ", ".join(allowed[i:i + 5]))
            if forbidden:
                sender.send_message(f"\n§cЗапрещенные блоки ({len(forbidden)}):")
                for i in range(0, len(forbidden), 5):
                    sender.send_message("§c" + ", ".join(forbidden[i:i + 5]))
            return True

        elif command.name == "set":
            if not isinstance(sender, Player): sender.send_message("§cТолько для игроков!"); return False
            if len(args) == 0: sender.send_message(f"§c/set <block>"); return False
            block_type = args[0]
            if self.is_block_forbidden(block_type): sender.send_message(f"§cЗапрещенный блок!"); return False
            sel = get_selection(sender)
            if sel.pos1 is None or sel.pos2 is None: sender.send_message("§cСначала выдели регион /wand!"); return False
            can_use, total, error = self.check_region_size(sel.pos1, sel.pos2)
            if not can_use: sender.send_message(f"§c{error}"); return False
            x1, y1, z1 = sel.pos1
            x2, y2, z2 = sel.pos2
            min_x, max_x = min(x1, x2), max(x1, x2)
            min_y, max_y = min(y1, y2), max(y1, y2)
            min_z, max_z = min(z1, z2), max(z1, z2)
            world = sender.dimension
            name = sender.name
            if name not in self.history: self.history[name] = []
            old_states = []
            for x in range(min_x, max_x + 1):
                for y in range(min_y, max_y + 1):
                    for z in range(min_z, max_z + 1):
                        try:
                            block = world.get_block_at(x, y, z)
                            if block: old_states.append(block.capture_state())
                        except:
                            pass
            changed = 0
            for x in range(min_x, max_x + 1):
                for y in range(min_y, max_y + 1):
                    for z in range(min_z, max_z + 1):
                        try:
                            block = world.get_block_at(x, y, z)
                            if block: block.set_type(block_type); changed += 1
                        except:
                            pass
            self.history[name].append(old_states)
            if len(self.history[name]) > 10: self.history[name].pop(0)
            sender.send_message(f"§a✓ Заменено {changed} блоков")
            return True

        elif command.name == "undo":
            if not isinstance(sender, Player): sender.send_message("§cТолько для игроков!"); return False
            name = sender.name
            if name not in self.history or len(self.history[name]) == 0: sender.send_message(
                "§cНечего отменять!"); return False
            old_states = self.history[name].pop()
            restored = 0
            for state in old_states:
                try:
                    state.update(); restored += 1
                except:
                    pass
            sender.send_message(f"§a✓ Восстановлено {restored} блоков")
            return True

        elif command.name == "show":
            if not isinstance(sender, Player): sender.send_message("§cТолько для игроков!"); return False
            sel = get_selection(sender)
            if sel.pos1 is None or sel.pos2 is None: sender.send_message("§cСначала выдели регион /wand!"); return False
            self.show_selection(sender, sel.pos1, sel.pos2)
            return True

        elif command.name == "copy":
            if not isinstance(sender, Player): sender.send_message("§cТолько для игроков!"); return False
            sel = get_selection(sender)
            if sel.pos1 is None or sel.pos2 is None: sender.send_message("§cСначала выдели регион /wand!"); return False
            x1, y1, z1 = sel.pos1
            x2, y2, z2 = sel.pos2
            min_x, max_x = min(x1, x2), max(x1, x2)
            min_y, max_y = min(y1, y2), max(y1, y2)
            min_z, max_z = min(z1, z2), max(z1, z2)
            size_x, size_y, size_z = max_x - min_x + 1, max_y - min_y + 1, max_z - min_z + 1
            world = sender.dimension
            states = []
            for x in range(min_x, max_x + 1):
                for y in range(min_y, max_y + 1):
                    for z in range(min_z, max_z + 1):
                        try:
                            block = world.get_block_at(x, y, z)
                            if block:
                                state = block.capture_state()
                                states.append((state, x - min_x, y - min_y, z - min_z))
                        except:
                            pass
            self.clipboard[sender.name] = {'states': states, 'size': (size_x, size_y, size_z)}
            sender.send_message(f"§a✓ Скопировано! {size_x}×{size_y}×{size_z} ({len(states)} блоков)")
            return True

        elif command.name == "cut":
            if not isinstance(sender, Player): sender.send_message("§cТолько для игроков!"); return False
            sel = get_selection(sender)
            if sel.pos1 is None or sel.pos2 is None: sender.send_message("§cСначала выдели регион /wand!"); return False
            x1, y1, z1 = sel.pos1
            x2, y2, z2 = sel.pos2
            min_x, max_x = min(x1, x2), max(x1, x2)
            min_y, max_y = min(y1, y2), max(y1, y2)
            min_z, max_z = min(z1, z2), max(z1, z2)
            size_x, size_y, size_z = max_x - min_x + 1, max_y - min_y + 1, max_z - min_z + 1
            world = sender.dimension
            states = []
            old_states = []
            for x in range(min_x, max_x + 1):
                for y in range(min_y, max_y + 1):
                    for z in range(min_z, max_z + 1):
                        try:
                            block = world.get_block_at(x, y, z)
                            if block:
                                state = block.capture_state()
                                states.append((state, x - min_x, y - min_y, z - min_z))
                                old_states.append(state)
                        except:
                            pass
            self.clipboard[sender.name] = {'states': states, 'size': (size_x, size_y, size_z)}
            if sender.name not in self.history: self.history[sender.name] = []
            for x in range(min_x, max_x + 1):
                for y in range(min_y, max_y + 1):
                    for z in range(min_z, max_z + 1):
                        try:
                            block = world.get_block_at(x, y, z)
                            if block: block.set_type("minecraft:air")
                        except:
                            pass
            self.history[sender.name].append(old_states)
            sender.send_message(f"§a✓ Вырезано! {size_x}×{size_y}×{size_z} ({len(states)} блоков)")
            return True

        elif command.name == "paste":
            if not isinstance(sender, Player): sender.send_message("§cТолько для игроков!"); return False
            name = sender.name
            if name not in self.clipboard: sender.send_message("§cБуфер пуст! Сначала /copy или /cut"); return False
            data = self.clipboard[name]
            states, size_x, size_y, size_z = data['states'], *data['size']
            direction = self.get_player_direction(sender)
            loc = sender.location
            base_x, base_y, base_z = int(loc.x + direction[0]), int(loc.y + direction[1]), int(loc.z + direction[2])
            world = sender.dimension
            if name not in self.history: self.history[name] = []
            old_states = []
            for state, rx, ry, rz in states:
                x, y, z = base_x + rx, base_y + ry, base_z + rz
                try:
                    block = world.get_block_at(x, y, z)
                    if block: old_states.append(block.capture_state())
                except:
                    pass
            for state, rx, ry, rz in states:
                x, y, z = base_x + rx, base_y + ry, base_z + rz
                try:
                    block = world.get_block_at(x, y, z)
                    if block:
                        block.set_type(state.type)
                        block.set_data(state.data)
                except:
                    pass
            self.history[name].append(old_states)
            sender.send_message(f"§a✓ Вставлено! {size_x}×{size_y}×{size_z}")
            return True

        return False

    def is_block_forbidden(self, block_type: str) -> bool:
        block_lower = block_type.lower()
        if block_lower in FORBIDDEN_BLOCKS: return True
        for synonym in FORBIDDEN_SYNONYMS:
            if synonym in block_lower: return True
        return False

    def check_region_size(self, pos1, pos2):
        if pos1 is None or pos2 is None: return False, 0, "Нет региона"
        x1, y1, z1 = pos1
        x2, y2, z2 = pos2
        size_x, size_y, size_z = abs(x2 - x1) + 1, abs(y2 - y1) + 1, abs(z2 - z1) + 1
        total = size_x * size_y * size_z
        if total > MAX_REGION_BLOCKS: return False, total, f"Максимум {MAX_REGION_BLOCKS} блоков, у тебя {total}"
        return True, total, None

    def show_selection(self, player, pos1, pos2, duration=10):
        x1, y1, z1 = pos1
        x2, y2, z2 = pos2
        min_x, max_x = min(x1, x2), max(x1, x2)
        min_y, max_y = min(y1, y2), max(y1, y2)
        min_z, max_z = min(z1, z2), max(z1, z2)
        player.send_message(f"§aРегион: {max_x - min_x + 1}×{max_y - min_y + 1}×{max_z - min_z + 1}")

    def get_player_direction(self, player):
        loc = player.location
        yaw, pitch = math.radians(loc.yaw), math.radians(loc.pitch)
        return (-math.sin(yaw) * math.cos(pitch), -math.sin(pitch), math.cos(yaw) * math.cos(pitch))

    @event_handler
    def on_chat(self, event: PlayerChatEvent):
        msg = event.message.strip()
        parts = msg.split(" ")
        first = parts[0].lower()
        if first in COMMANDS_WITHOUT_SLASH:
            event.is_cancelled = True
            cmd_name = COMMANDS_WITHOUT_SLASH[first]
            cmd = self.get_command(cmd_name)
            if cmd: self.on_command(event.player, cmd, parts[1:] if len(parts) > 1 else [])

    @event_handler
    def on_player_interact(self, event: PlayerInteractEvent):
        try:
            player = event.player
            item = player.inventory.item_in_main_hand
            if not item or not item.nbt: return
            action = str(event.action).lower()
            block = event.block

            if "worldedit_wand" in item.nbt:
                if block is None: return
                event.cancelled = True
                current_time = time.time()
                last_time = self.last_click_time.get(player.name, 0)
                if current_time - last_time < 0.15: return
                self.last_click_time[player.name] = current_time
                sel = get_selection(player)
                new_pos = (block.x, block.y, block.z)
                if "left" in action:
                    sel.pos1 = new_pos
                    player.send_message(f"§a✓ Позиция 1: {block.x}, {block.y}, {block.z}")
                elif "right" in action:
                    sel.pos2 = new_pos
                    player.send_message(f"§a✓ Позиция 2: {block.x}, {block.y}, {block.z}")
                if sel.pos1 and sel.pos2: self.show_selection(player, sel.pos1, sel.pos2)
                return

            if "worldedit_show" in item.nbt:
                event.cancelled = True
                if "right" in action:
                    now = time.time()
                    last = self.last_show_time.get(player.name, 0)
                    if now - last < 10:
                        player.send_message(f"§cПодожди {10 - int(now - last)} сек!");
                        return
                    self.last_show_time[player.name] = now
                    sel = get_selection(player)
                    if sel.pos1 is None or sel.pos2 is None:
                        player.send_message("§cСначала выдели регион топориком!");
                        return
                    self.show_selection(player, sel.pos1, sel.pos2)
                return

            we_action = self._get_we_action(item)
            if we_action and "right" in action:
                event.cancelled = True
                cmd = self.get_command(we_action)
                if cmd: self.on_command(player, cmd, [])
                return

        except Exception as e:
            self.logger.error(f"Interact error: {e}")

    @event_handler
    def on_block_break(self, event: BlockBreakEvent):
        try:
            player = event.player
            item = player.inventory.item_in_main_hand
            block = event.block

            # WE предметы не ломают блоки
            if self._is_we_item(item):
                event.cancelled = True
                return

            # Шалкер в креативе - переносим в инвентарь
            if block and "shulker" in str(block.type).lower():
                event.cancelled = True
                block_type = str(block.type)
                state = block.capture_state()

                # Создаём предмет шалкера
                shulker_item = ItemStack(block_type, 1)
                nbt = shulker_item.nbt or CompoundTag()

                # Копируем содержимое из BlockState
                if hasattr(state, '__dict__') and 'data' in state.__dict__:
                    pass  # NBT уже внутри state

                shulker_item.nbt = nbt
                meta = shulker_item.item_meta
                if meta:
                    meta.display_name = block_type.replace("minecraft:", "").replace("_", " ").title()
                    shulker_item.set_item_meta(meta)

                block.set_type("minecraft:air")
                player.inventory.add_item(shulker_item)
                player.send_message("§aШалкер добавлен в инвентарь")
                return

        except Exception as e:
            self.logger.error(f"Block break error: {e}")