import array
import json
import math
import os
import random
import sys
import pygame

# Initialize Pygame and Mixer
pygame.init()
try:
    pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=512)
except Exception:
    pass

# Base Constants
DEFAULT_WIDTH = 800
DEFAULT_HEIGHT = 600
FPS = 60

# Aesthetic Palette
DARK_BG = (20, 24, 36)
WHITE = (245, 247, 250)
GRAY = (100, 115, 135)
LIGHT_GRAY = (170, 185, 205)
DARK_GRAY = (35, 42, 56)
GOLD = (245, 185, 20)
CYAN = (6, 182, 212)
BLUE = (59, 130, 246)
RED = (225, 29, 72)
GREEN = (34, 197, 94)

# Confirmation Modal Specific Colors
MODAL_BG = (30, 27, 58)             # Rich Deep Slate Indigo
MODAL_WARN_TEXT = (255, 77, 77)     # High-Visibility Coral Red
FOOTER_TEXT_COLOR = (180, 210, 240)  # Bright Crisp Blue-White for Footer

# Button Aesthetic Themes
BTN_UNIFORM = (45, 38, 84)
BTN_PARROT_GREEN_HOVER = (163, 230, 53)  # Parrot Green Hover
BTN_PARROT_TEXT_HOVER = (15, 23, 42)     # Dark Charcoal Text on Hover

# 10 Level Color Palettes
LEVEL_PALETTES = {
    1: [(14, 165, 233), (59, 130, 246), (6, 182, 212), (20, 184, 166)],
    2: [(239, 68, 68), (249, 115, 22), (234, 179, 8), (250, 204, 21)],
    3: [(34, 197, 94), (16, 185, 129), (20, 184, 166), (132, 204, 22)],
    4: [(168, 85, 247), (217, 70, 239), (236, 72, 153), (192, 132, 252)],
    5: [(244, 63, 94), (249, 115, 22), (234, 179, 8), (168, 85, 247)],
    6: [(148, 163, 184), (203, 213, 225), (56, 189, 248), (99, 102, 241)],
    7: [(220, 38, 38), (185, 28, 28), (234, 88, 12), (202, 138, 4)],
    8: [(14, 165, 233), (168, 85, 247), (236, 72, 153), (99, 102, 241)],
    9: [(132, 204, 22), (234, 179, 8), (34, 197, 94), (16, 185, 129)],
    10: [
        (239, 68, 68),
        (249, 115, 22),
        (234, 179, 8),
        (34, 197, 94),
        (59, 130, 246),
        (168, 85, 247),
    ],
}

# Display Setup
screen = pygame.display.set_mode(
    (DEFAULT_WIDTH, DEFAULT_HEIGHT), pygame.RESIZABLE
)
pygame.display.set_caption("Brick Breaker - Campaign Mode")
clock = pygame.time.Clock()

# Fonts
font = pygame.font.SysFont("Segoe UI", 19, bold=True)
large_font = pygame.font.SysFont("Segoe UI", 38, bold=True)

# Stylish Aesthetic Title Font (Art Arcade Style)
try:
    title_font = pygame.font.SysFont("Impact", 54)
except Exception:
    title_font = pygame.font.SysFont("Trebuchet MS", 52, bold=True)

footer_font = pygame.font.SysFont("Segoe UI", 13, bold=True)
modal_title_font = pygame.font.SysFont("Segoe UI", 24, bold=True)
modal_body_font = pygame.font.SysFont("Segoe UI", 16, bold=True)

# Storage Paths
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SAVE_FILE = os.path.join(SCRIPT_DIR, "save_data.json")
IMAGE_PATH = os.path.join(SCRIPT_DIR, "background.jpg")


def create_tone_sound(freq, duration=0.1, wave_type="sine", vol=0.25):
    try:
        sample_rate = 44100
        n_samples = int(sample_rate * duration)
        buf = array.array("h")
        for i in range(n_samples):
            t = float(i) / sample_rate
            if wave_type == "sine":
                val = math.sin(2.0 * math.pi * freq * t)
            elif wave_type == "paddle":
                # Resonant tone for slider hit
                decay = max(0.0, 1.0 - (i / n_samples))
                val = math.sin(2.0 * math.pi * (freq + (i * 0.5)) * t) * decay
            elif wave_type == "pop":
                decay = max(0.0, 1.0 - (i / n_samples))
                val = math.sin(2.0 * math.pi * (freq - (i * 2)) * t) * decay
            elif wave_type == "gameover":
                f = max(50.0, freq - (i * 0.03))
                val = (
                    1.0
                    if math.sin(2.0 * math.pi * f * t) > 0
                    else -1.0
                ) * max(0.0, 1.0 - (i / n_samples))
            elif wave_type == "fanfare":
                step = int(i / (sample_rate * 0.08))
                f = freq * (1.25**step)
                val = math.sin(2.0 * math.pi * f * t)
            else:
                val = math.sin(2.0 * math.pi * freq * t)

            buf.append(int(val * 32767 * vol))
        return pygame.mixer.Sound(buffer=buf)
    except Exception:
        return None


snd_paddle_hit = create_tone_sound(320, 0.08, wave_type="paddle", vol=0.35)
snd_brick_pop = create_tone_sound(680, 0.06, wave_type="pop", vol=0.3)
snd_gameover = create_tone_sound(400, 0.6, wave_type="gameover", vol=0.35)
snd_congratulations = create_tone_sound(440, 0.4, wave_type="fanfare", vol=0.3)


def load_all_user_data():
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "active_profile": "Rakesh",
        "profiles": {"Rakesh": {"unlocked_level": 1, "high_score": 0}},
    }


def save_all_user_data(data):
    try:
        with open(SAVE_FILE, "w") as f:
            json.dump(data, f, indent=4)
    except Exception as e:
        print(f"Save error: {e}")


def create_procedural_background():
    bg = pygame.Surface((DEFAULT_WIDTH, DEFAULT_HEIGHT))
    bg.fill(DARK_BG)
    for _ in range(120):
        sx, sy = random.randint(0, DEFAULT_WIDTH), random.randint(
            0, DEFAULT_HEIGHT
        )
        size, b = random.randint(1, 3), random.randint(100, 220)
        pygame.draw.circle(bg, (b, b, b), (sx, sy), size)
    return bg


def load_background():
    try:
        bg = pygame.image.load(IMAGE_PATH)
        return pygame.transform.scale(bg, (DEFAULT_WIDTH, DEFAULT_HEIGHT))
    except Exception:
        return create_procedural_background()


background_image = load_background()


def draw_vector_heart(surface, x, y, size=18, color=RED):
    r = size // 2
    pygame.draw.circle(surface, color, (x - r // 2, y - r // 4), r // 2 + 1)
    pygame.draw.circle(surface, color, (x + r // 2, y - r // 4), r // 2 + 1)
    points = [(x - r - 1, y - r // 4), (x + r + 1, y - r // 4), (x, y + r)]
    pygame.draw.polygon(surface, color, points)


class Dropdown:

    def __init__(
        self, x, y, width, height, options, selected_option, on_select
    ):
        self.rect = pygame.Rect(x, y, width, height)
        self.options = options
        self.selected_option = selected_option
        self.on_select = on_select
        self.is_open = False
        self.hovered_option = -1

    def draw(self, surface):
        pygame.draw.rect(surface, BTN_UNIFORM, self.rect, border_radius=6)
        pygame.draw.rect(surface, CYAN, self.rect, width=2, border_radius=6)

        txt = font.render(f"User: {self.selected_option}", True, WHITE)
        txt_rect = txt.get_rect()

        total_w = txt_rect.width + 16
        start_x = self.rect.centerx - (total_w // 2)
        txt_rect.topleft = (start_x, self.rect.centery - txt_rect.height // 2)
        surface.blit(txt, txt_rect)

        # Vector Down-Arrow Triangle
        arrow_x = start_x + txt_rect.width + 10
        arrow_y = self.rect.centery - 2
        arrow_pts = [
            (arrow_x - 5, arrow_y - 3),
            (arrow_x + 5, arrow_y - 3),
            (arrow_x, arrow_y + 4),
        ]
        pygame.draw.polygon(surface, CYAN, arrow_pts)

        if self.is_open:
            for i, opt in enumerate(self.options):
                opt_rect = pygame.Rect(
                    self.rect.x,
                    self.rect.y + (i + 1) * (self.rect.height + 2),
                    self.rect.width,
                    self.rect.height,
                )
                bg_col = (
                    BTN_PARROT_GREEN_HOVER
                    if i == self.hovered_option
                    else DARK_GRAY
                )
                text_col = (
                    BTN_PARROT_TEXT_HOVER
                    if i == self.hovered_option
                    else (GOLD if opt == self.selected_option else WHITE)
                )
                pygame.draw.rect(surface, bg_col, opt_rect, border_radius=4)
                pygame.draw.rect(
                    surface, CYAN, opt_rect, width=1, border_radius=4
                )

                opt_txt = font.render(opt, True, text_col)
                surface.blit(opt_txt, opt_txt.get_rect(center=opt_rect.center))

    def check_hover(self, pos):
        if self.rect.collidepoint(pos):
            return True
        if self.is_open:
            self.hovered_option = -1
            for i in range(len(self.options)):
                opt_rect = pygame.Rect(
                    self.rect.x,
                    self.rect.y + (i + 1) * (self.rect.height + 2),
                    self.rect.width,
                    self.rect.height,
                )
                if opt_rect.collidepoint(pos):
                    self.hovered_option = i
                    return True
        return False

    def handle_event(self, event, pos):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(pos):
                self.is_open = not self.is_open
                return True
            elif self.is_open:
                for i, opt in enumerate(self.options):
                    opt_rect = pygame.Rect(
                        self.rect.x,
                        self.rect.y + (i + 1) * (self.rect.height + 2),
                        self.rect.width,
                        self.rect.height,
                    )
                    if opt_rect.collidepoint(pos):
                        self.selected_option = opt
                        self.on_select(opt)
                        self.is_open = False
                        return True
                self.is_open = False
        return False


class Button3D:

    def __init__(
        self,
        text,
        x,
        y,
        width,
        height,
        callback,
        enabled=True,
        color=BTN_UNIFORM,
        hover_color=BTN_PARROT_GREEN_HOVER,
        hover_text_color=BTN_PARROT_TEXT_HOVER,
        icon=None,
    ):
        self.text = text
        self.rect = pygame.Rect(x, y, width, height)
        self.callback = callback
        self.is_hovered = False
        self.enabled = enabled
        self.base_color = color
        self.hover_color = hover_color
        self.hover_text_color = hover_text_color
        self.icon = icon

    def draw_vector_icon(self, surface, center_x, center_y, color):
        if self.icon == "replay":
            arc_rect = pygame.Rect(center_x - 7, center_y - 7, 14, 14)
            pygame.draw.arc(surface, color, arc_rect, 0.5, 5.5, 2)
            arrow_pts = [
                (center_x + 3, center_y - 8),
                (center_x + 8, center_y - 5),
                (center_x + 3, center_y - 2),
            ]
            pygame.draw.polygon(surface, color, arrow_pts)

        elif self.icon == "menu":
            pygame.draw.line(
                surface,
                color,
                (center_x - 6, center_y - 5),
                (center_x + 6, center_y - 5),
                2,
            )
            pygame.draw.line(
                surface, color, (center_x - 6, center_y), (center_x + 6, center_y), 2
            )
            pygame.draw.line(
                surface,
                color,
                (center_x - 6, center_y + 5),
                (center_x + 6, center_y + 5),
                2,
            )

        elif self.icon == "exit":
            pygame.draw.line(
                surface,
                color,
                (center_x - 5, center_y - 5),
                (center_x + 5, center_y + 5),
                2,
            )
            pygame.draw.line(
                surface,
                color,
                (center_x - 5, center_y + 5),
                (center_x + 5, center_y - 5),
                2,
            )

    def draw(self, surface):
        if not self.enabled:
            face_color, shadow_color, text_color, depth = (
                (35, 42, 54),
                (20, 24, 30),
                GRAY,
                2,
            )
        elif self.is_hovered:
            face_color, shadow_color, text_color, depth = (
                self.hover_color,
                (15, 20, 30),
                self.hover_text_color,
                3,
            )
        else:
            face_color, shadow_color, text_color, depth = (
                self.base_color,
                (20, 26, 38),
                (235, 240, 250),
                5,
            )

        offset_y = 5 - depth if self.enabled else 3
        shadow_rect = pygame.Rect(
            self.rect.x, self.rect.y + 5, self.rect.width, self.rect.height
        )
        face_rect = pygame.Rect(
            self.rect.x,
            self.rect.y + offset_y,
            self.rect.width,
            self.rect.height,
        )

        pygame.draw.rect(surface, shadow_color, shadow_rect, border_radius=8)
        pygame.draw.rect(surface, face_color, face_rect, border_radius=8)

        if self.enabled:
            light = tuple(min(255, c + 45) for c in face_color)
            pygame.draw.line(
                surface, light, face_rect.topleft, face_rect.topright, 2
            )
            pygame.draw.line(
                surface, light, face_rect.topleft, face_rect.bottomleft, 2
            )

        border = CYAN if self.is_hovered and self.enabled else (75, 65, 120)
        pygame.draw.rect(surface, border, face_rect, width=2, border_radius=8)

        txt_surf = font.render(self.text, True, text_color)

        if self.icon:
            total_w = txt_surf.get_width() + 20
            start_x = face_rect.centerx - (total_w // 2)
            icon_cx = start_x + 8
            text_x = start_x + 22

            self.draw_vector_icon(
                surface, icon_cx, face_rect.centery, text_color
            )
            surface.blit(
                txt_surf, (text_x, face_rect.centery - txt_surf.get_height() // 2)
            )
        else:
            surface.blit(txt_surf, txt_surf.get_rect(center=face_rect.center))

    def check_hover(self, pos):
        self.is_hovered = self.rect.collidepoint(pos) and self.enabled

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.is_hovered and self.enabled:
                self.callback()


class Particle:

    def __init__(self, x, y, color):
        self.x, self.y, self.color = x, y, color
        self.vx = random.uniform(-5, 5)
        self.vy = random.uniform(-6, 3)
        self.size = random.randint(3, 6)
        self.lifetime = 25

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.25
        self.lifetime -= 1

    def draw(self, surface):
        if self.lifetime > 0:
            alpha = int((self.lifetime / 25) * 255)
            p_surf = pygame.Surface(
                (self.size * 2, self.size * 2), pygame.SRCALPHA
            )
            pygame.draw.circle(
                p_surf,
                (*self.color[:3], alpha),
                (self.size, self.size),
                self.size,
            )
            surface.blit(
                p_surf, (int(self.x) - self.size, int(self.y) - self.size)
            )


class Paddle:

    def __init__(self, width=120):
        self.width, self.height = width, 18
        self.x = (DEFAULT_WIDTH - self.width) // 2
        self.y = DEFAULT_HEIGHT - 45
        self.vx, self.accel, self.friction, self.max_speed = (
            0.0,
            1.4,
            0.82,
            11.0,
        )
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)

    def update_keyboard(self, dx):
        if dx != 0:
            self.vx = max(
                -self.max_speed, min(self.max_speed, self.vx + dx * self.accel)
            )
        else:
            self.vx *= self.friction

    def update_mouse(self, target_x):
        diff = target_x - (self.x + self.width / 2)
        self.vx = max(
            -self.max_speed * 1.3, min(self.max_speed * 1.3, diff * 0.28)
        )

    def move(self):
        self.x = max(0, min(DEFAULT_WIDTH - self.width, self.x + self.vx))
        self.rect.x = int(self.x)

    def draw(self, surface):
        pygame.draw.rect(surface, BLUE, self.rect, border_radius=6)
        highlight = pygame.Rect(
            self.rect.x, self.rect.y, self.width, self.height // 2
        )
        pygame.draw.rect(
            surface,
            (120, 180, 255),
            highlight,
            border_top_left_radius=6,
            border_top_right_radius=6,
        )
        pygame.draw.rect(surface, WHITE, self.rect, width=1, border_radius=6)


class Ball:

    def __init__(self, speed=5.0):
        self.radius, self.base_speed = 8, speed
        self.reset()

    def reset(self):
        self.x, self.y = DEFAULT_WIDTH // 2, DEFAULT_HEIGHT - 70
        self.dx = self.base_speed * random.choice([-0.8, 0.8])
        self.dy = -self.base_speed
        self.rect = pygame.Rect(
            self.x - self.radius,
            self.y - self.radius,
            self.radius * 2,
            self.radius * 2,
        )

    def move(self):
        self.x += self.dx
        self.y += self.dy

        if self.x - self.radius <= 0 or self.x + self.radius >= DEFAULT_WIDTH:
            self.dx *= -1
        if self.y - self.radius <= 0:
            self.dy *= -1

        self.rect.x = int(self.x - self.radius)
        self.rect.y = int(self.y - self.radius)

    def draw(self, surface):
        pygame.draw.circle(
            surface, WHITE, (int(self.x), int(self.y)), self.radius
        )
        pygame.draw.circle(
            surface,
            (200, 220, 255),
            (int(self.x) - 2, int(self.y) - 2),
            self.radius // 2,
        )


class Brick:

    def __init__(self, x, y, width, height, color, points, hp=1):
        self.rect = pygame.Rect(x, y, width, height)
        self.color, self.points, self.max_hp, self.hp = color, points, hp, hp

    def hit(self):
        self.hp -= 1
        return self.hp <= 0

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect, border_radius=3)
        light = tuple(min(255, c + 70) for c in self.color)
        dark = tuple(max(0, c - 70) for c in self.color)
        pygame.draw.line(
            surface, light, self.rect.topleft, self.rect.topright, 2
        )
        pygame.draw.line(
            surface, light, self.rect.topleft, self.rect.bottomleft, 2
        )
        pygame.draw.line(
            surface, dark, self.rect.bottomleft, self.rect.bottomright, 2
        )
        pygame.draw.line(
            surface, dark, self.rect.topright, self.rect.bottomright, 2
        )

        if self.max_hp > 1 and self.hp < self.max_hp:
            pygame.draw.line(
                surface, (10, 10, 10), self.rect.topleft, self.rect.bottomright, 2
            )


def load_level_bricks(level_num):
    bricks = []
    cols, bw, bh, pad, offset_top, offset_left = 10, 72, 20, 6, 60, 12
    rows = min(3 + (level_num // 2), 7)
    palette = LEVEL_PALETTES.get(level_num, LEVEL_PALETTES[1])

    for r in range(rows):
        row_color = palette[r % len(palette)]
        for c in range(cols):
            x = offset_left + c * (bw + pad)
            y = offset_top + r * (bh + pad)
            hp, pts = 1, 10 * level_num

            if level_num >= 2 and r == 0:
                hp = 2
                pts *= 2
            if level_num >= 4 and r == 1:
                hp = 2
            if level_num >= 6 and (r + c) % 2 == 0:
                hp = 3
                pts *= 3

            if level_num in (3, 5, 7) and (c < r or c >= cols - r):
                continue

            bricks.append(Brick(x, y, bw, bh, row_color, pts, hp))
    return bricks


class Game:

    def __init__(self):
        self.game_surface = pygame.Surface((DEFAULT_WIDTH, DEFAULT_HEIGHT))

        self.save_data = load_all_user_data()
        self.active_profile = self.save_data.get("active_profile", "Rakesh")
        if self.active_profile not in self.save_data["profiles"]:
            self.save_data["profiles"][self.active_profile] = {
                "unlocked_level": 1,
                "high_score": 0,
            }

        self.current_level = 1
        self.score, self.lives = 0, 3
        self.input_text = ""
        self.renaming_user = None
        self.user_to_delete = None

        self.state = "MENU"
        self.paddle = Paddle()
        self.ball = Ball()
        self.bricks, self.particles = [], []
        self.game_over = self.game_won = False
        self.drop_timer = 0
        self.drop_interval = 60 * 12

        self.init_menus()

    @property
    def unlocked_level(self):
        return self.save_data["profiles"][self.active_profile][
            "unlocked_level"
        ]

    @unlocked_level.setter
    def unlocked_level(self, val):
        self.save_data["profiles"][self.active_profile]["unlocked_level"] = val
        save_all_user_data(self.save_data)

    @property
    def high_score(self):
        return self.save_data["profiles"][self.active_profile]["high_score"]

    @high_score.setter
    def high_score(self, val):
        self.save_data["profiles"][self.active_profile]["high_score"] = val
        save_all_user_data(self.save_data)

    def set_level(self, lvl):
        self.current_level = lvl
        self.paddle = Paddle(width=max(60, 130 - (lvl * 6)))
        self.ball = Ball(speed=4.5 + (lvl * 0.4))
        self.bricks = load_level_bricks(lvl)
        self.particles.clear()
        self.lives = 3
        self.drop_timer, self.drop_interval = 0, max(60 * 5, 60 * (13 - lvl))
        self.game_over = self.game_won = False
        self.state = "PLAYING"

    def select_user(self, name):
        if name in self.save_data["profiles"]:
            self.active_profile = name
            self.save_data["active_profile"] = name
            save_all_user_data(self.save_data)
            self.rebuild_dropdowns()
            self.refresh_level_buttons()
            self.refresh_profile_buttons()

    def confirm_delete_user(self, name):
        if len(self.save_data["profiles"]) > 1:
            self.user_to_delete = name

    def execute_delete_user(self):
        if self.user_to_delete and self.user_to_delete in self.save_data["profiles"]:
            name = self.user_to_delete
            del self.save_data["profiles"][name]
            if self.active_profile == name:
                self.active_profile = list(self.save_data["profiles"].keys())[0]
                self.save_data["active_profile"] = self.active_profile
            save_all_user_data(self.save_data)
            self.rebuild_dropdowns()
            self.refresh_profile_buttons()
        self.user_to_delete = None

    def cancel_delete_user(self):
        self.user_to_delete = None

    def rename_user(self, old_name, new_name):
        new_name = new_name.strip()
        if (
            new_name
            and old_name in self.save_data["profiles"]
            and new_name not in self.save_data["profiles"]
        ):
            self.save_data["profiles"][new_name] = self.save_data[
                "profiles"
            ].pop(old_name)
            if self.active_profile == old_name:
                self.active_profile = new_name
                self.save_data["active_profile"] = new_name
            save_all_user_data(self.save_data)
            self.renaming_user = None
            self.input_text = ""
            self.rebuild_dropdowns()
            self.refresh_profile_buttons()

    def create_new_user(self, name):
        name = name.strip()
        if name and name not in self.save_data["profiles"]:
            self.save_data["profiles"][name] = {
                "unlocked_level": 1,
                "high_score": 0,
            }
            self.select_user(name)

    def submit_profile_action(self):
        if self.input_text.strip():
            if self.renaming_user:
                self.rename_user(self.renaming_user, self.input_text)
            else:
                self.create_new_user(self.input_text)
            self.input_text = ""

    def rebuild_dropdowns(self):
        profiles = list(self.save_data["profiles"].keys())
        self.main_dropdown = Dropdown(
            DEFAULT_WIDTH // 2 - 130,
            130,
            260,
            38,
            profiles,
            self.active_profile,
            self.select_user,
        )
        self.hs_dropdown = Dropdown(
            DEFAULT_WIDTH // 2 - 130,
            150,
            260,
            38,
            profiles,
            self.active_profile,
            lambda p: None,
        )

    def init_menus(self):
        bw, bh = 320, 48
        cx = DEFAULT_WIDTH // 2 - bw // 2

        self.rebuild_dropdowns()

        self.main_menu_buttons = [
            Button3D(
                "Start Game",
                cx,
                195,
                bw,
                bh,
                lambda: setattr(self, "state", "LEVEL_SELECT"),
            ),
            Button3D(
                "Profiles",
                cx,
                260,
                bw,
                bh,
                lambda: setattr(self, "state", "PROFILES"),
            ),
            Button3D(
                "High Score",
                cx,
                325,
                bw,
                bh,
                lambda: setattr(self, "state", "HIGH_SCORE"),
            ),
            Button3D("Exit Game", cx, 390, bw, bh, sys.exit),
        ]

        self.pause_menu_buttons = [
            Button3D(
                "Resume Level",
                cx,
                200,
                bw,
                bh,
                lambda: setattr(self, "state", "PLAYING"),
            ),
            Button3D(
                "Restart Level",
                cx,
                260,
                bw,
                bh,
                lambda: self.set_level(self.current_level),
            ),
            Button3D(
                "Main Menu",
                cx,
                320,
                bw,
                bh,
                lambda: setattr(self, "state", "MENU"),
            ),
        ]

        go_bw, go_gap = 105, 15
        go_total_w = (3 * go_bw) + (2 * go_gap)
        go_start_x = (DEFAULT_WIDTH - go_total_w) // 2

        self.game_over_buttons = [
            Button3D(
                "Replay",
                go_start_x,
                300,
                go_bw,
                42,
                lambda: self.set_level(self.current_level),
                icon="replay",
            ),
            Button3D(
                "Menu",
                go_start_x + go_bw + go_gap,
                300,
                go_bw,
                42,
                lambda: setattr(self, "state", "MENU"),
                icon="menu",
            ),
            Button3D(
                "Exit",
                go_start_x + (go_bw + go_gap) * 2,
                300,
                go_bw,
                42,
                sys.exit,
                icon="exit",
            ),
        ]

        self.win_buttons = [
            Button3D(
                "Next Level",
                cx,
                280,
                bw,
                bh,
                lambda: (
                    self.set_level(self.current_level + 1)
                    if self.current_level < 10
                    else None
                ),
            ),
            Button3D(
                "Replay Level",
                cx,
                340,
                bw,
                bh,
                lambda: self.set_level(self.current_level),
            ),
            Button3D(
                "Level Select",
                cx,
                400,
                bw,
                bh,
                lambda: setattr(self, "state", "LEVEL_SELECT"),
            ),
        ]

        self.add_profile_button = Button3D(
            "Add",
            DEFAULT_WIDTH // 2 + 85,
            120,
            75,
            40,
            self.submit_profile_action,
        )

        self.confirm_yes_btn = Button3D(
            "Yes",
            DEFAULT_WIDTH // 2 - 110,
            330,
            100,
            40,
            self.execute_delete_user,
        )

        self.confirm_no_btn = Button3D(
            "No",
            DEFAULT_WIDTH // 2 + 10,
            330,
            100,
            40,
            self.cancel_delete_user,
        )

        self.back_button = Button3D(
            "Back", cx, 490, bw, bh, lambda: setattr(self, "state", "MENU")
        )
        self.refresh_level_buttons()
        self.refresh_profile_buttons()

    def refresh_profile_buttons(self):
        self.profile_action_buttons = []
        y = 190
        for name in list(self.save_data["profiles"].keys())[:4]:
            is_active = name == self.active_profile
            b_sel = Button3D(
                f"► {name}" if is_active else name,
                DEFAULT_WIDTH // 2 - 180,
                y,
                190,
                38,
                lambda n=name: self.select_user(n),
                color=(65, 55, 115) if is_active else BTN_UNIFORM,
            )
            b_ren = Button3D(
                "Rename",
                DEFAULT_WIDTH // 2 + 20,
                y,
                75,
                38,
                lambda n=name: self.start_rename(n),
            )
            b_del = Button3D(
                "X",
                DEFAULT_WIDTH // 2 + 105,
                y,
                40,
                38,
                lambda n=name: self.confirm_delete_user(n),
                enabled=(len(self.save_data["profiles"]) > 1),
            )
            self.profile_action_buttons.extend([b_sel, b_ren, b_del])
            y += 50

    def start_rename(self, name):
        self.renaming_user = name
        self.input_text = name

    def refresh_level_buttons(self):
        self.level_buttons = []
        grid_cols, bw, bh, gap = 5, 110, 50, 20
        start_x = (
            DEFAULT_WIDTH - (grid_cols * bw + (grid_cols - 1) * gap)
        ) // 2
        start_y = 150

        for i in range(1, 11):
            r, c = (i - 1) // grid_cols, (i - 1) % grid_cols
            x, y = start_x + c * (bw + gap), start_y + r * (bh + gap)
            unlocked = i <= self.unlocked_level
            btn = Button3D(
                f"Lvl {i}",
                x,
                y,
                bw,
                bh,
                lambda lvl=i: self.set_level(lvl),
                enabled=unlocked,
                color=(65, 55, 115) if unlocked else (30, 35, 45),
            )
            self.level_buttons.append(btn)

    def draw_clipart_logo(self, surface, x, y):
        """Draws 3D brick clipart icon with generous horizontal spacing from title."""
        r1 = pygame.Rect(x, y + 8, 38, 20)
        pygame.draw.rect(surface, RED, r1, border_radius=3)
        pygame.draw.rect(
            surface, (255, 120, 120), (x, y + 8, 38, 5), border_radius=2
        )
        pygame.draw.rect(surface, WHITE, r1, width=1, border_radius=3)

        r2 = pygame.Rect(x + 18, y - 10, 38, 20)
        pygame.draw.rect(surface, CYAN, r2, border_radius=3)
        pygame.draw.rect(
            surface, (150, 240, 255), (x + 18, y - 10, 38, 5), border_radius=2
        )
        pygame.draw.rect(surface, WHITE, r2, width=1, border_radius=3)

        pygame.draw.circle(surface, GOLD, (x + 52, y + 26), 6)

    def draw_aesthetic_title(self, surface, text, center_x, top_y):
        """Renders a stylish 3D layered Giffy/Arcade style title banner."""
        # Layer 1: Dark 3D Shadow
        s_shadow = title_font.render(text, True, (10, 12, 22))
        surface.blit(s_shadow, (center_x - s_shadow.get_width() // 2 + 4, top_y + 4))

        # Layer 2: Neon Cyan Glow Stroke
        s_glow = title_font.render(text, True, CYAN)
        surface.blit(s_glow, (center_x - s_glow.get_width() // 2 - 2, top_y - 1))
        surface.blit(s_glow, (center_x - s_glow.get_width() // 2 + 2, top_y + 1))

        # Layer 3: Main Crisp White Face
        s_main = title_font.render(text, True, WHITE)
        surface.blit(s_main, (center_x - s_main.get_width() // 2, top_y))

    def create_shatter_effect(self, brick):
        if snd_brick_pop:
            snd_brick_pop.play()
        for _ in range(14):
            px, py = random.randint(
                brick.rect.left, brick.rect.right
            ), random.randint(brick.rect.top, brick.rect.bottom)
            self.particles.append(Particle(px, py, brick.color))

    def handle_events(self):
        mouse_pos = pygame.mouse.get_pos()
        sw, sh = screen.get_size()
        scaled_mouse = (
            int(mouse_pos[0] * (DEFAULT_WIDTH / sw)),
            int(mouse_pos[1] * (DEFAULT_HEIGHT / sh)),
        )

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if self.user_to_delete:
                self.confirm_yes_btn.check_hover(scaled_mouse)
                self.confirm_yes_btn.handle_event(event)
                self.confirm_no_btn.check_hover(scaled_mouse)
                self.confirm_no_btn.handle_event(event)
                continue

            if self.state == "MENU" and self.main_dropdown.handle_event(
                event, scaled_mouse
            ):
                continue
            if self.state == "HIGH_SCORE" and self.hs_dropdown.handle_event(
                event, scaled_mouse
            ):
                continue

            if self.state == "PROFILES":
                self.add_profile_button.check_hover(scaled_mouse)
                self.add_profile_button.handle_event(event)

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        self.submit_profile_action()
                    elif event.key == pygame.K_BACKSPACE:
                        self.input_text = self.input_text[:-1]
                    elif len(self.input_text) < 12 and event.unicode.isalnum():
                        self.input_text += event.unicode

            if (
                event.type == pygame.MOUSEMOTION
                and self.state == "PLAYING"
                and not self.game_over
                and not self.game_won
            ):
                self.paddle.update_mouse(scaled_mouse[0])

            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_p):
                    if self.state == "PLAYING":
                        self.state = "PAUSED"
                    elif self.state == "PAUSED":
                        self.state = "PLAYING"

            if self.state == "MENU" and not self.main_dropdown.is_open:
                for btn in self.main_menu_buttons:
                    btn.check_hover(scaled_mouse)
                    btn.handle_event(event)

            elif self.state == "PROFILES":
                for btn in self.profile_action_buttons:
                    btn.check_hover(scaled_mouse)
                    btn.handle_event(event)
                self.back_button.check_hover(scaled_mouse)
                self.back_button.handle_event(event)

            elif self.state == "PAUSED":
                for btn in self.pause_menu_buttons:
                    btn.check_hover(scaled_mouse)
                    btn.handle_event(event)

            elif self.state == "LEVEL_SELECT":
                for btn in self.level_buttons:
                    btn.check_hover(scaled_mouse)
                    btn.handle_event(event)
                self.back_button.check_hover(scaled_mouse)
                self.back_button.handle_event(event)

            elif self.state == "HIGH_SCORE" and not self.hs_dropdown.is_open:
                self.back_button.check_hover(scaled_mouse)
                self.back_button.handle_event(event)

            elif self.state == "PLAYING":
                if self.game_over:
                    for btn in self.game_over_buttons:
                        btn.check_hover(scaled_mouse)
                        btn.handle_event(event)
                elif self.game_won:
                    for btn in self.win_buttons:
                        btn.check_hover(scaled_mouse)
                        btn.handle_event(event)

    def update(self):
        for p in self.particles[:]:
            p.update()
            if p.lifetime <= 0:
                self.particles.remove(p)

        if self.state == "PLAYING" and not self.game_over and not self.game_won:
            keys = pygame.key.get_pressed()
            dx = (-1 if keys[pygame.K_LEFT] or keys[pygame.K_a] else 0) + (
                1 if keys[pygame.K_RIGHT] or keys[pygame.K_d] else 0
            )
            self.paddle.update_keyboard(dx)
            self.paddle.move()
            self.ball.move()

            self.drop_timer += 1
            if self.drop_timer >= self.drop_interval:
                self.drop_timer = 0
                for brick in self.bricks:
                    brick.rect.y += 22
                    if brick.rect.bottom >= self.paddle.rect.top:
                        self.game_over = True
                        if snd_gameover:
                            snd_gameover.play()

            # Slider Paddle Collision with Bounce Sound
            if self.ball.rect.colliderect(self.paddle.rect) and self.ball.dy > 0:
                self.ball.dy *= -1
                if snd_paddle_hit:
                    snd_paddle_hit.play()
                hit_offset = (self.ball.x - self.paddle.x) / self.paddle.width
                self.ball.dx = max(
                    -10.0,
                    min(
                        10.0,
                        (hit_offset - 0.5) * 9.0 + self.paddle.vx * 0.35,
                    ),
                )

            for brick in self.bricks[:]:
                if self.ball.rect.colliderect(brick.rect):
                    self.ball.dy *= -1
                    if brick.hit():
                        self.create_shatter_effect(brick)
                        self.bricks.remove(brick)
                        self.score += brick.points
                        if self.score > self.high_score:
                            self.high_score = self.score
                    break

            if not self.bricks:
                self.game_won = True
                if snd_congratulations:
                    snd_congratulations.play()
                if self.current_level < 10:
                    self.unlocked_level = max(
                        self.unlocked_level, self.current_level + 1
                    )
                    self.refresh_level_buttons()

            if self.ball.y + self.ball.radius >= DEFAULT_HEIGHT:
                self.lives -= 1
                if self.lives <= 0:
                    self.game_over = True
                    if snd_gameover:
                        snd_gameover.play()
                else:
                    self.ball.reset()

    def draw_developer_footer(self):
        copy_txt = footer_font.render(
            "© 2026 RD Developers Pvt Ltd. All Rights Reserved.", True, FOOTER_TEXT_COLOR
        )
        self.game_surface.blit(
            copy_txt,
            (DEFAULT_WIDTH // 2 - copy_txt.get_width() // 2, DEFAULT_HEIGHT - 25),
        )

    def draw_delete_confirmation_modal(self):
        overlay = pygame.Surface((DEFAULT_WIDTH, DEFAULT_HEIGHT))
        overlay.set_alpha(210)
        overlay.fill((10, 12, 18))
        self.game_surface.blit(overlay, (0, 0))

        box_rect = pygame.Rect(DEFAULT_WIDTH // 2 - 230, 175, 460, 220)
        pygame.draw.rect(self.game_surface, MODAL_BG, box_rect, border_radius=12)
        pygame.draw.rect(self.game_surface, RED, box_rect, width=2, border_radius=12)

        t1 = modal_title_font.render(f"Delete profile '{self.user_to_delete}'?", True, GOLD)
        t2 = modal_body_font.render("Are you sure you want to delete this user profile?", True, WHITE)
        t3 = modal_body_font.render("This process is permanent and cannot be undone.", True, MODAL_WARN_TEXT)

        self.game_surface.blit(t1, (DEFAULT_WIDTH // 2 - t1.get_width() // 2, 205))
        self.game_surface.blit(t2, (DEFAULT_WIDTH // 2 - t2.get_width() // 2, 255))
        self.game_surface.blit(t3, (DEFAULT_WIDTH // 2 - t3.get_width() // 2, 285))

        self.confirm_yes_btn.draw(self.game_surface)
        self.confirm_no_btn.draw(self.game_surface)

    def draw(self):
        self.game_surface.blit(background_image, (0, 0))

        if self.state in ("PLAYING", "PAUSED"):
            for brick in self.bricks:
                brick.draw(self.game_surface)
            for p in self.particles:
                p.draw(self.game_surface)

            self.paddle.draw(self.game_surface)
            self.ball.draw(self.game_surface)

            lvl_txt = font.render(f"Level: {self.current_level}/10", True, GOLD)
            user_txt = font.render(f"User: {self.active_profile}", True, CYAN)
            score_txt = font.render(f"Score: {self.score}", True, WHITE)

            self.game_surface.blit(lvl_txt, (15, 12))
            self.game_surface.blit(user_txt, (150, 12))
            self.game_surface.blit(score_txt, (310, 12))

            for h in range(3):
                hx = DEFAULT_WIDTH - 80 + (h * 24)
                color = RED if h < self.lives else DARK_GRAY
                draw_vector_heart(self.game_surface, hx, 22, size=18, color=color)

            if self.game_over or self.game_won:
                overlay = pygame.Surface((DEFAULT_WIDTH, DEFAULT_HEIGHT))
                overlay.set_alpha(170)
                overlay.fill((10, 12, 18))
                self.game_surface.blit(overlay, (0, 0))

                if self.game_over:
                    msg = large_font.render("GAME OVER", True, RED)
                    self.game_surface.blit(
                        msg, (DEFAULT_WIDTH // 2 - msg.get_width() // 2, 220)
                    )
                    for btn in self.game_over_buttons:
                        btn.draw(self.game_surface)

                elif self.game_won:
                    msg = large_font.render("LEVEL COMPLETE!", True, GREEN)
                    self.game_surface.blit(
                        msg, (DEFAULT_WIDTH // 2 - msg.get_width() // 2, 190)
                    )
                    for btn in self.win_buttons:
                        btn.draw(self.game_surface)

        if self.state in ("MENU", "PAUSED"):
            if self.state == "PAUSED":
                overlay = pygame.Surface((DEFAULT_WIDTH, DEFAULT_HEIGHT))
                overlay.set_alpha(180)
                overlay.fill((10, 12, 18))
                self.game_surface.blit(overlay, (0, 0))

            title_str = "PAUSED" if self.state == "PAUSED" else "BRICK BREAKER"
            title_x = DEFAULT_WIDTH // 2

            if self.state == "MENU":
                # Draw Clipart Logo with extra spacing (shifted left by 195px)
                self.draw_clipart_logo(self.game_surface, title_x - 225, 65)
                # Render Stylish Layered Art Title Banner
                self.draw_aesthetic_title(self.game_surface, title_str, title_x + 25, 50)
            else:
                title = title_font.render(title_str, True, WHITE)
                self.game_surface.blit(title, (title_x - title.get_width() // 2, 50))

            buttons = (
                self.pause_menu_buttons
                if self.state == "PAUSED"
                else self.main_menu_buttons
            )
            for btn in buttons:
                btn.draw(self.game_surface)

            if self.state == "MENU":
                self.main_dropdown.check_hover(
                    (
                        int(
                            pygame.mouse.get_pos()[0]
                            * (DEFAULT_WIDTH / screen.get_width())
                        ),
                        int(
                            pygame.mouse.get_pos()[1]
                            * (DEFAULT_HEIGHT / screen.get_height())
                        ),
                    )
                )
                self.main_dropdown.draw(self.game_surface)
                self.draw_developer_footer()

        elif self.state == "PROFILES":
            title = title_font.render("PROFILES", True, CYAN)
            self.game_surface.blit(
                title, (DEFAULT_WIDTH // 2 - title.get_width() // 2, 40)
            )

            input_box = pygame.Rect(DEFAULT_WIDTH // 2 - 180, 120, 255, 40)
            pygame.draw.rect(
                self.game_surface, DARK_GRAY, input_box, border_radius=6
            )
            pygame.draw.rect(
                self.game_surface, CYAN, input_box, width=2, border_radius=6
            )

            cursor = "|" if (pygame.time.get_ticks() // 500) % 2 == 0 else ""
            display_str = self.input_text + cursor

            txt = font.render(display_str, True, WHITE)
            self.game_surface.blit(txt, (input_box.x + 10, input_box.y + 8))

            self.add_profile_button.draw(self.game_surface)

            for btn in self.profile_action_buttons:
                btn.draw(self.game_surface)

            self.back_button.draw(self.game_surface)

            if self.user_to_delete:
                self.draw_delete_confirmation_modal()

            self.draw_developer_footer()

        elif self.state == "LEVEL_SELECT":
            title = title_font.render("SELECT LEVEL", True, GOLD)
            self.game_surface.blit(
                title, (DEFAULT_WIDTH // 2 - title.get_width() // 2, 40)
            )

            for btn in self.level_buttons:
                btn.draw(self.game_surface)

            self.back_button.draw(self.game_surface)
            self.draw_developer_footer()

        elif self.state == "HIGH_SCORE":
            title = title_font.render("HIGH SCORE", True, GOLD)
            self.game_surface.blit(
                title, (DEFAULT_WIDTH // 2 - title.get_width() // 2, 70)
            )

            selected_user = self.hs_dropdown.selected_option
            user_data = self.save_data["profiles"].get(
                selected_user, {"high_score": 0, "unlocked_level": 1}
            )

            score_disp = large_font.render(
                f"{user_data['high_score']} PTS", True, WHITE
            )
            lvl_disp = font.render(
                f"Max Level Unlocked: Level {user_data['unlocked_level']}",
                True,
                CYAN,
            )

            self.game_surface.blit(
                score_disp,
                (DEFAULT_WIDTH // 2 - score_disp.get_width() // 2, 220),
            )
            self.game_surface.blit(
                lvl_disp, (DEFAULT_WIDTH // 2 - lvl_disp.get_width() // 2, 280)
            )

            self.back_button.draw(self.game_surface)

            self.hs_dropdown.check_hover(
                (
                    int(
                        pygame.mouse.get_pos()[0]
                        * (DEFAULT_WIDTH / screen.get_width())
                    ),
                    int(
                        pygame.mouse.get_pos()[1]
                        * (DEFAULT_HEIGHT / screen.get_height())
                    ),
                )
            )
            self.hs_dropdown.draw(self.game_surface)
            self.draw_developer_footer()

        scaled_win = pygame.transform.smoothscale(
            self.game_surface, screen.get_size()
        )
        screen.blit(scaled_win, (0, 0))
        pygame.display.flip()

    def run(self):
        while True:
            clock.tick(FPS)
            self.handle_events()
            self.update()
            self.draw()


if __name__ == "__main__":
    game = Game()
    game.run()