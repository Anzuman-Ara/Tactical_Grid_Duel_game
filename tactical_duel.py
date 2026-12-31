import array
import math
import random
import sys
from collections import deque
import pygame

# --- CONSTANTS & CONFIGURATION ---
GRID_SIZE = 10
CELL_SIZE = 68
BOARD_PX = GRID_SIZE * CELL_SIZE
BOARD_PAD = 22
HUD_WIDTH = 330
WINDOW_WIDTH = BOARD_PX + BOARD_PAD * 2 + HUD_WIDTH
WINDOW_HEIGHT = BOARD_PX + BOARD_PAD * 2
FPS = 60

# Atmospheric Dark-Fantasy Palette
COLOR_BG = (11, 16, 28)
COLOR_BG_INNER = (17, 25, 42)
COLOR_PANEL = (18, 26, 44)
COLOR_PANEL_LIGHT = (28, 39, 64)
COLOR_PANEL_BORDER = (58, 76, 112)

COLOR_TILE_A = (32, 43, 64)
COLOR_TILE_B = (39, 52, 76)
COLOR_TILE_EDGE = (22, 30, 46)

COLOR_TEXT = (241, 245, 249)
COLOR_TEXT_MUTED = (148, 163, 184)
COLOR_GOLD = (250, 204, 21)
COLOR_GREEN = (52, 211, 153)
COLOR_RED = (248, 113, 113)
COLOR_CYAN = (34, 211, 238)
COLOR_BLUE = (96, 165, 250)
COLOR_PURPLE = (192, 132, 252)

# Unit Colors
COLOR_KNIGHT = (59, 130, 246)
COLOR_KNIGHT_ACCENT = (191, 219, 254)
COLOR_ARCHER = (6, 182, 212)
COLOR_ARCHER_ACCENT = (165, 243, 252)
COLOR_SNIPER = (147, 51, 234)
COLOR_SNIPER_ACCENT = (216, 180, 254)
COLOR_BERSERKER = (239, 68, 68)
COLOR_BERSERKER_ACCENT = (254, 202, 202)
COLOR_WARLORD = (220, 38, 38)
COLOR_WARLORD_ACCENT = (253, 224, 71)


# --- LEVEL DEFINITIONS ---
LEVELS = {
    1: {
        "name": "Ruined Courtyard",
        "bg": (11, 16, 28),
        "glow": (37, 56, 94, 48),
        "tile_a": (32, 43, 64),
        "tile_b": (39, 52, 76),
        "pillar_side": (42, 52, 70),
        "pillar_top": (79, 94, 120),
        "pillar_trim": (116, 134, 166),
        "moss_a": (52, 115, 88),
        "moss_b": (74, 148, 112),
        "mote_color": (125, 211, 252),
        "obstacles": {(3, 2), (3, 3), (3, 4), (6, 5), (6, 6), (6, 7), (4, 8), (5, 8)},
        "knight_spawn": (1, 4),
        "enemies": [
            {
                "name": "Goblin Archer", "role": "archer", "x": 8, "y": 2,
                "hp": 26, "attack": 9, "move_range": 3, "attack_range": 4,
                "color": COLOR_ARCHER, "accent": COLOR_ARCHER_ACCENT, "label": "A", "elite": False,
            },
            {
                "name": "Goblin Berserker", "role": "berserker", "x": 8, "y": 7,
                "hp": 34, "attack": 12, "move_range": 3, "attack_range": 1,
                "color": COLOR_BERSERKER, "accent": COLOR_BERSERKER_ACCENT, "label": "B", "elite": False,
            },
        ],
    },
    2: {
        "name": "Ember Sanctum",
        "bg": (18, 12, 22),
        "glow": (120, 48, 42, 52),
        "tile_a": (44, 34, 48),
        "tile_b": (54, 41, 58),
        "pillar_side": (58, 38, 44),
        "pillar_top": (98, 68, 78),
        "pillar_trim": (156, 102, 108),
        "moss_a": (146, 64, 14),
        "moss_b": (234, 88, 12),
        "mote_color": (253, 186, 116),
        "obstacles": {
            (2, 1), (2, 2), (2, 7),
            (4, 4), (5, 4), (4, 5), (5, 5),
            (7, 2), (7, 7), (7, 8),
        },
        "knight_spawn": (1, 4),
        "enemies": [
            {
                "name": "Goblin Sniper", "role": "archer", "x": 8, "y": 1,
                "hp": 24, "attack": 11, "move_range": 3, "attack_range": 5,
                "color": COLOR_SNIPER, "accent": COLOR_SNIPER_ACCENT, "label": "S", "elite": True,
            },
            {
                "name": "Goblin Warlord", "role": "berserker", "x": 8, "y": 5,
                "hp": 42, "attack": 14, "move_range": 3, "attack_range": 1,
                "color": COLOR_WARLORD, "accent": COLOR_WARLORD_ACCENT, "label": "W", "elite": True,
            },
            {
                "name": "Goblin Archer", "role": "archer", "x": 8, "y": 8,
                "hp": 26, "attack": 9, "move_range": 3, "attack_range": 4,
                "color": COLOR_ARCHER, "accent": COLOR_ARCHER_ACCENT, "label": "A", "elite": False,
            },
        ],
    },
}


# --- PROCEDURAL SOUND SYNTHESIZER ---
class SoundFX:
    """Generates lightweight procedural arcade/tactical sounds with no external files."""

    def __init__(self):
        self.enabled = False
        self.muted = False
        self.sounds = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self.enabled = True
            self._build_sounds()
        except pygame.error:
            self.enabled = False

    def _tone(self, freq_start, freq_end, duration, volume=0.22, wave="sine", noise_mix=0.0):
        sample_rate = 22050
        n_samples = int(sample_rate * duration)
        buf = array.array("h")
        phase = 0.0
        for i in range(n_samples):
            progress = i / max(1, n_samples - 1)
            freq = freq_start + (freq_end - freq_start) * progress
            phase += 2.0 * math.pi * freq / sample_rate

            if wave == "square":
                s = 1.0 if math.sin(phase) >= 0 else -1.0
            elif wave == "saw":
                s = 2.0 * ((phase / (2.0 * math.pi)) % 1.0) - 1.0
            else:
                s = math.sin(phase)

            if noise_mix > 0:
                s = s * (1.0 - noise_mix) + (random.uniform(-1.0, 1.0) * noise_mix)

            attack = min(1.0, i / max(1, int(sample_rate * 0.008)))
            decay = (1.0 - progress) ** 1.8
            val = int(max(-32767, min(32767, s * attack * decay * volume * 32767)))
            buf.append(val)
        return pygame.mixer.Sound(buffer=buf.tobytes())

    def _build_sounds(self):
        self.sounds["step"] = self._tone(160, 85, 0.06, 0.12, "sine", noise_mix=0.35)
        self.sounds["slash"] = self._tone(420, 110, 0.14, 0.24, "saw", noise_mix=0.55)
        self.sounds["crit"] = self._tone(680, 140, 0.22, 0.30, "square", noise_mix=0.35)
        self.sounds["bow"] = self._tone(520, 260, 0.10, 0.20, "sine", noise_mix=0.25)
        self.sounds["hit"] = self._tone(150, 48, 0.15, 0.28, "square", noise_mix=0.55)
        self.sounds["defend"] = self._tone(360, 620, 0.18, 0.18, "sine", noise_mix=0.05)
        self.sounds["heal"] = self._tone(440, 880, 0.28, 0.18, "sine", noise_mix=0.0)
        self.sounds["select"] = self._tone(520, 660, 0.05, 0.10, "sine")
        self.sounds["victory"] = self._tone(440, 880, 0.45, 0.22, "sine")
        self.sounds["level_up"] = self._tone(392, 784, 0.38, 0.22, "sine")
        self.sounds["defeat"] = self._tone(240, 90, 0.50, 0.24, "saw", noise_mix=0.15)
        self.sounds["death"] = self._tone(190, 42, 0.35, 0.28, "saw", noise_mix=0.60)

    def play(self, name):
        if self.enabled and not self.muted and name in self.sounds:
            try:
                self.sounds[name].play()
            except pygame.error:
                pass


# --- COORDINATE HELPERS ---
def grid_to_screen(gx, gy):
    return (
        BOARD_PAD + gx * CELL_SIZE + CELL_SIZE // 2,
        BOARD_PAD + gy * CELL_SIZE + CELL_SIZE // 2,
    )


def screen_to_grid(sx, sy):
    gx = (sx - BOARD_PAD) // CELL_SIZE
    gy = (sy - BOARD_PAD) // CELL_SIZE
    if 0 <= gx < GRID_SIZE and 0 <= gy < GRID_SIZE:
        return int(gx), int(gy)
    return None


def lerp(a, b, t):
    return a + (b - a) * t


def ease_out_cubic(t):
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_quad(t):
    return 2 * t * t if t < 0.5 else 1 - ((-2 * t + 2) ** 2) / 2


# --- VFX & PHYSICS ENTITIES ---
class Particle:
    def __init__(self, x, y, vx, vy, color, size, life, gravity=260.0, fade=True, floor_y=None):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.size = size
        self.life = life
        self.max_life = life
        self.gravity = gravity
        self.fade = fade
        self.floor_y = floor_y

    def update(self, dt):
        self.life -= dt
        self.vy += self.gravity * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        if self.floor_y is not None and self.y > self.floor_y:
            self.y = self.floor_y
            self.vy *= -0.45
            self.vx *= 0.72
        return self.life > 0

    def draw(self, surface):
        alpha = max(0, min(255, int(255 * (self.life / self.max_life)))) if self.fade else 255
        radius = max(1, int(self.size * (0.35 + 0.65 * (self.life / self.max_life))))
        s = pygame.Surface((radius * 2 + 2, radius * 2 + 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color[:3], alpha), (radius + 1, radius + 1), radius)
        surface.blit(s, (int(self.x - radius - 1), int(self.y - radius - 1)))


class FloatingText:
    def __init__(self, x, y, text, color, scale=1.0, life=1.05):
        self.x = x
        self.y = y
        self.vy = -68.0
        self.text = text
        self.color = color
        self.scale = scale
        self.life = life
        self.max_life = life

    def update(self, dt):
        self.life -= dt
        self.y += self.vy * dt
        self.vy *= 0.94
        return self.life > 0

    def draw(self, surface, font):
        progress = 1.0 - (self.life / self.max_life)
        alpha = int(255 * (1.0 - max(0.0, (progress - 0.55) / 0.45)))
        pop = 1.0 + 0.35 * math.exp(-progress * 10.0)
        rendered = font.render(self.text, True, self.color)
        shadow = font.render(self.text, True, (10, 12, 20))
        w = max(1, int(rendered.get_width() * self.scale * pop))
        h = max(1, int(rendered.get_height() * self.scale * pop))
        r_scaled = pygame.transform.smoothscale(rendered, (w, h))
        s_scaled = pygame.transform.smoothscale(shadow, (w, h))
        r_scaled.set_alpha(alpha)
        s_scaled.set_alpha(alpha)
        surface.blit(s_scaled, (int(self.x - w // 2 + 2), int(self.y - h // 2 + 2)))
        surface.blit(r_scaled, (int(self.x - w // 2), int(self.y - h // 2)))


class SlashEffect:
    def __init__(self, x, y, angle, color, radius=40, duration=0.22):
        self.x = x
        self.y = y
        self.angle = angle
        self.color = color
        self.radius = radius
        self.life = duration
        self.duration = duration

    def update(self, dt):
        self.life -= dt
        return self.life > 0

    def draw(self, surface):
        t = 1.0 - (self.life / self.duration)
        alpha = int(240 * (1.0 - t))
        size = int(self.radius * 2.6)
        s = pygame.Surface((size, size), pygame.SRCALPHA)
        cx, cy = size // 2, size // 2
        arc_rect = pygame.Rect(cx - self.radius, cy - self.radius, self.radius * 2, self.radius * 2)
        start = -self.angle - 0.95 + t * 0.55
        end = -self.angle + 0.95 - t * 0.15
        width = max(2, int(10 * (1.0 - t)))
        pygame.draw.arc(s, (*self.color[:3], alpha), arc_rect, start, end, width)
        pygame.draw.arc(s, (255, 255, 255, min(255, alpha)), arc_rect.inflate(-6, -6), start + 0.1, end - 0.1, max(1, width // 2))
        surface.blit(s, (int(self.x - cx), int(self.y - cy)))


class RingPulse:
    def __init__(self, x, y, color, max_radius=55, duration=0.45):
        self.x = x
        self.y = y
        self.color = color
        self.max_radius = max_radius
        self.life = duration
        self.duration = duration

    def update(self, dt):
        self.life -= dt
        return self.life > 0

    def draw(self, surface):
        t = 1.0 - (self.life / self.duration)
        r = max(4, int(self.max_radius * ease_out_cubic(t)))
        alpha = int(220 * (1.0 - t))
        s = pygame.Surface((r * 2 + 8, r * 2 + 8), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color[:3], alpha), (r + 4, r + 4), r, max(1, int(5 * (1.0 - t))))
        surface.blit(s, (int(self.x - r - 4), int(self.y - r - 4)))


class ArrowProjectile:
    def __init__(self, start_xy, end_xy, color=COLOR_ARCHER_ACCENT, duration=0.34, arc_height=46, on_hit=None):
        self.sx, self.sy = start_xy
        self.ex, self.ey = end_xy
        self.x, self.y = start_xy
        self.color = color
        self.duration = duration
        self.arc_height = arc_height
        self.elapsed = 0.0
        self.on_hit = on_hit
        self.trail = deque(maxlen=10)
        self.angle = math.atan2(self.ey - self.sy, self.ex - self.sx)

    def update(self, dt):
        self.elapsed += dt
        t = min(1.0, self.elapsed / self.duration)
        prev_x, prev_y = self.x, self.y
        self.x = lerp(self.sx, self.ex, t)
        linear_y = lerp(self.sy, self.ey, t)
        arc_offset = -4.0 * self.arc_height * t * (1.0 - t)
        self.y = linear_y + arc_offset
        if abs(self.x - prev_x) + abs(self.y - prev_y) > 0.01:
            self.angle = math.atan2(self.y - prev_y, self.x - prev_x)
        self.trail.append((self.x, self.y))

        if t >= 1.0:
            if self.on_hit:
                self.on_hit()
            return False
        return True

    def draw(self, surface):
        for i in range(1, len(self.trail)):
            p0 = self.trail[i - 1]
            p1 = self.trail[i]
            alpha = int(185 * (i / len(self.trail)))
            s = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
            pygame.draw.line(s, (*self.color[:3], alpha), p0, p1, 3)
            surface.blit(s, (0, 0))

        cos_a, sin_a = math.cos(self.angle), math.sin(self.angle)
        tail = (self.x - cos_a * 16, self.y - sin_a * 16)
        tip = (self.x + cos_a * 12, self.y + sin_a * 12)
        pygame.draw.line(surface, (217, 179, 130), tail, tip, 3)

        perp_x, perp_y = -sin_a, cos_a
        head_pts = [
            tip,
            (tip[0] - cos_a * 7 + perp_x * 4, tip[1] - sin_a * 7 + perp_y * 4),
            (tip[0] - cos_a * 7 - perp_x * 4, tip[1] - sin_a * 7 - perp_y * 4),
        ]
        pygame.draw.polygon(surface, (226, 232, 240), head_pts)

        f1 = (tail[0] + cos_a * 4 + perp_x * 4, tail[1] + sin_a * 4 + perp_y * 4)
        f2 = (tail[0] + cos_a * 4 - perp_x * 4, tail[1] + sin_a * 4 - perp_y * 4)
        pygame.draw.line(surface, self.color, tail, f1, 2)
        pygame.draw.line(surface, self.color, tail, f2, 2)


# --- UNIT CLASS WITH ANIMATIONS & VECTOR SPRITES ---
class Unit:
    def __init__(self, name, role, x, y, hp, attack, move_range, attack_range, team, color, accent, label, elite=False):
        self.name = name
        self.role = role  # 'knight', 'archer', 'berserker'
        self.x = x
        self.y = y
        self.hp = hp
        self.max_hp = hp
        self.display_hp = float(hp)
        self.attack = attack
        self.move_range = move_range
        self.attack_range = attack_range
        self.team = team
        self.color = color
        self.accent = accent
        self.label = label
        self.elite = elite
        self.is_defending = False
        self.enraged = False
        self.stunned = False
        self.facing = 1 if team == "player" else -1

        px, py = grid_to_screen(x, y)
        self.vx = float(px)
        self.vy = float(py)
        self.hop_z = 0.0
        self.scale_x = 1.0
        self.scale_y = 1.0
        self.flash_timer = 0.0
        self.bob_phase = random.uniform(0, math.tau)
        self.offset_x = 0.0
        self.offset_y = 0.0
        self.recoil_vx = 0.0
        self.recoil_vy = 0.0
        self.death_alpha = 255.0

    def is_alive(self):
        return self.hp > 0

    def snap_to_grid(self):
        px, py = grid_to_screen(self.x, self.y)
        self.vx, self.vy = float(px), float(py)

    def apply_recoil(self, dx, dy, strength=180.0):
        dist = math.hypot(dx, dy) or 1.0
        self.recoil_vx += (dx / dist) * strength
        self.recoil_vy += (dy / dist) * strength
        self.scale_x = 1.24
        self.scale_y = 0.78
        self.flash_timer = 0.14

    def update(self, dt):
        self.bob_phase += dt * 3.4
        self.scale_x = lerp(self.scale_x, 1.0, min(1.0, dt * 12.0))
        self.scale_y = lerp(self.scale_y, 1.0, min(1.0, dt * 12.0))

        spring_k = 140.0
        damping = 14.0
        ax = -spring_k * self.offset_x - damping * self.recoil_vx
        ay = -spring_k * self.offset_y - damping * self.recoil_vy
        self.recoil_vx += ax * dt
        self.recoil_vy += ay * dt
        self.offset_x += self.recoil_vx * dt
        self.offset_y += self.recoil_vy * dt

        if self.flash_timer > 0:
            self.flash_timer = max(0.0, self.flash_timer - dt)

        if self.display_hp > self.hp:
            self.display_hp = max(float(self.hp), self.display_hp - dt * 26.0)
        else:
            self.display_hp = float(self.hp)

        if not self.is_alive():
            self.death_alpha = max(0.0, self.death_alpha - dt * 320.0)

    def get_draw_pos(self):
        bob = math.sin(self.bob_phase) * 2.2 if self.is_alive() else 0.0
        return (self.vx + self.offset_x, self.vy + self.offset_y - self.hop_z + bob)

    def draw_shadow(self, surface):
        if self.death_alpha <= 2:
            return
        scale = max(0.45, 1.0 - self.hop_z / 65.0)
        sw = int(38 * scale)
        sh = int(16 * scale)
        s = pygame.Surface((sw + 4, sh + 4), pygame.SRCALPHA)
        alpha = int(115 * (self.death_alpha / 255.0) * scale)
        pygame.draw.ellipse(s, (4, 8, 16, alpha), (2, 2, sw, sh))
        surface.blit(s, (int(self.vx + self.offset_x - sw // 2 - 2), int(self.vy + self.offset_y + 14 - sh // 2)))

    def draw(self, surface):
        if self.death_alpha <= 2:
            return

        cx, cy = self.get_draw_pos()
        canvas_size = 96
        sp = pygame.Surface((canvas_size, canvas_size), pygame.SRCALPHA)
        ox, oy = canvas_size // 2, canvas_size // 2
        f = self.facing

        # Subtle elite aura
        if self.elite and self.is_alive():
            pulse = 25 + math.sin(self.bob_phase * 2.0) * 3
            pygame.draw.circle(sp, (*self.accent[:3], 42), (ox, oy), int(pulse))

        # Enrage aura
        if self.enraged and self.is_alive():
            pulse = 24 + math.sin(self.bob_phase * 2.6) * 4
            pygame.draw.circle(sp, (239, 68, 68, 78), (ox, oy), int(pulse))

        # Defend shield aura
        if self.is_defending and self.is_alive():
            pulse = 29 + math.sin(self.bob_phase * 2.2) * 2.5
            pygame.draw.circle(sp, (56, 189, 248, 55), (ox, oy), int(pulse))
            pygame.draw.circle(sp, (125, 211, 252, 210), (ox, oy), int(pulse), 2)

        if self.role == "knight":
            self._draw_knight(sp, ox, oy, f)
        elif self.role == "archer":
            self._draw_archer(sp, ox, oy, f)
        else:
            self._draw_berserker(sp, ox, oy, f)

        if self.flash_timer > 0:
            mask = pygame.mask.from_surface(sp)
            flash_pts = mask.to_surface(
                setcolor=(255, 255, 255, int(200 * (self.flash_timer / 0.14))),
                unsetcolor=(0, 0, 0, 0),
            )
            sp.blit(flash_pts, (0, 0))

        tw = max(1, int(canvas_size * self.scale_x))
        th = max(1, int(canvas_size * self.scale_y))
        scaled = pygame.transform.smoothscale(sp, (tw, th))
        if self.death_alpha < 255:
            scaled.set_alpha(int(self.death_alpha))
        surface.blit(scaled, (int(cx - tw // 2), int(cy - th // 2)))

        if self.stunned and self.is_alive():
            for i in range(3):
                ang = self.bob_phase * 2.4 + i * (math.tau / 3.0)
                sx = cx + math.cos(ang) * 16
                sy = cy - 42 + math.sin(ang) * 5
                pygame.draw.circle(surface, COLOR_GOLD, (int(sx), int(sy)), 3)
                pygame.draw.circle(surface, (255, 255, 255), (int(sx), int(sy)), 1)

        if self.is_alive():
            bw, bh = 44, 6
            bx, by = int(cx - bw // 2), int(cy - 33)
            pygame.draw.rect(surface, (10, 14, 24), (bx - 1, by - 1, bw + 2, bh + 2), border_radius=3)
            pygame.draw.rect(surface, (51, 65, 85), (bx, by, bw, bh), border_radius=2)
            ghost_w = max(0, int(bw * (self.display_hp / self.max_hp)))
            if ghost_w > 0:
                pygame.draw.rect(surface, (254, 240, 138), (bx, by, ghost_w, bh), border_radius=2)
            hp_ratio = max(0.0, self.hp / self.max_hp)
            hp_color = COLOR_GREEN if self.team == "player" else (COLOR_PURPLE if self.elite and self.role == "archer" else COLOR_RED)
            if self.team == "player" and hp_ratio < 0.35:
                hp_color = COLOR_RED
            fill_w = int(bw * hp_ratio)
            if fill_w > 0:
                pygame.draw.rect(surface, hp_color, (bx, by, fill_w, bh), border_radius=2)

    def _draw_knight(self, sp, ox, oy, f):
        cape_sway = math.sin(self.bob_phase * 1.3) * 3
        cape_pts = [(ox - f * 4, oy - 6), (ox - f * 20, oy + 14 + cape_sway), (ox - f * 6, oy + 18)]
        pygame.draw.polygon(sp, (30, 64, 175), cape_pts)

        hilt = (ox + f * 12, oy + 2)
        tip = (ox + f * 26, oy - 18)
        pygame.draw.line(sp, (226, 232, 240), hilt, tip, 4)
        pygame.draw.line(sp, (255, 255, 255), hilt, tip, 1)
        pygame.draw.line(sp, COLOR_GOLD, (ox + f * 7, oy + 1), (ox + f * 17, oy + 4), 3)

        pygame.draw.ellipse(sp, (37, 99, 235), (ox - 13, oy - 4, 26, 24))
        pygame.draw.ellipse(sp, (147, 197, 253), (ox - 9, oy - 1, 18, 11))
        pygame.draw.ellipse(sp, (226, 232, 240), (ox - 13, oy - 4, 26, 24), 2)

        plume = [(ox - f * 2, oy - 22), (ox - f * 14, oy - 25), (ox - f * 16, oy - 16), (ox - f * 4, oy - 17)]
        pygame.draw.polygon(sp, COLOR_GOLD, plume)
        pygame.draw.circle(sp, (203, 213, 225), (ox, oy - 12), 11)
        pygame.draw.circle(sp, (100, 116, 139), (ox, oy - 12), 11, 2)
        pygame.draw.line(sp, (15, 23, 42), (ox + f * 1, oy - 12), (ox + f * 9, oy - 12), 3)
        pygame.draw.line(sp, (125, 211, 252), (ox + f * 3, oy - 12), (ox + f * 7, oy - 12), 1)

        sx = ox + (f * 13 if self.is_defending else f * 9)
        sy = oy + 5
        shield = [
            (sx - 6, sy - 9),
            (sx + 6, sy - 9),
            (sx + 7, sy + 2),
            (sx, sy + 11),
            (sx - 7, sy + 2),
        ]
        pygame.draw.polygon(sp, (59, 130, 246) if self.is_defending else (29, 78, 216), shield)
        pygame.draw.polygon(sp, COLOR_GOLD, shield, 2)
        pygame.draw.line(sp, COLOR_KNIGHT_ACCENT, (sx, sy - 7), (sx, sy + 8), 2)

    def _draw_archer(self, sp, ox, oy, f):
        c_dark = (max(0, self.color[0] - 35), max(0, self.color[1] - 45), max(0, self.color[2] - 45))
        pygame.draw.line(sp, (120, 53, 15), (ox - f * 10, oy - 12), (ox - f * 4, oy + 6), 5)
        pygame.draw.circle(sp, self.accent, (ox - f * 11, oy - 13), 2)

        cloak = [(ox - 12, oy + 18), (ox + 12, oy + 18), (ox + 9, oy - 4), (ox - 9, oy - 4)]
        pygame.draw.polygon(sp, c_dark, cloak)
        pygame.draw.polygon(sp, self.color, cloak, 2)

        hood = [(ox - 12, oy - 3), (ox + 12, oy - 3), (ox + f * 4, oy - 22), (ox - f * 10, oy - 19)]
        pygame.draw.polygon(sp, c_dark, hood)
        pygame.draw.polygon(sp, self.accent, hood, 2)
        pygame.draw.circle(sp, (15, 23, 42), (ox + f * 2, oy - 10), 6)
        eye_col = (240, 171, 252) if self.elite else COLOR_GOLD
        pygame.draw.circle(sp, eye_col, (ox + f * 4, oy - 11), 2)

        pygame.draw.polygon(sp, (34, 197, 94), [(ox - f * 8, oy - 11), (ox - f * 16, oy - 15), (ox - f * 10, oy - 6)])

        bow_rect = pygame.Rect(ox + f * 10 - 10, oy - 15, 20, 30)
        start_a = -1.25 if f > 0 else math.pi - 1.25
        end_a = 1.25 if f > 0 else math.pi + 1.25
        bow_col = self.accent if self.elite else (180, 120, 62)
        pygame.draw.arc(sp, bow_col, bow_rect, start_a, end_a, 4)
        str_x = ox + f * 12
        pygame.draw.line(sp, (226, 232, 240), (str_x, oy - 13), (str_x, oy + 13), 1)

    def _draw_berserker(self, sp, ox, oy, f):
        c_dark = (max(0, self.color[0] - 60), max(0, self.color[1] - 25), max(0, self.color[2] - 25))
        pygame.draw.ellipse(sp, c_dark, (ox - 16, oy - 6, 32, 26))
        pygame.draw.ellipse(sp, (248, 113, 113), (ox - 11, oy - 3, 22, 11))
        pygame.draw.ellipse(sp, COLOR_GOLD if self.elite else (127, 29, 29), (ox - 16, oy - 6, 32, 26), 2)

        pauldron_col = (217, 119, 6) if self.elite else (71, 85, 105)
        pygame.draw.circle(sp, pauldron_col, (ox - 13, oy - 1), 6)
        pygame.draw.circle(sp, pauldron_col, (ox + 13, oy - 1), 6)

        shaft_end = (ox + f * 22, oy - 16)
        pygame.draw.line(sp, (120, 53, 15), (ox + f * 8, oy + 10), shaft_end, 4)
        blade = [
            shaft_end,
            (shaft_end[0] + f * 10, shaft_end[1] - 4),
            (shaft_end[0] + f * 8, shaft_end[1] + 9),
            (shaft_end[0] - f * 2, shaft_end[1] + 6),
        ]
        pygame.draw.polygon(sp, COLOR_GOLD if self.elite else (203, 213, 225), blade)
        pygame.draw.polygon(sp, (255, 255, 255), blade, 1)

        pygame.draw.circle(sp, (22, 163, 74), (ox, oy - 12), 10)
        pygame.draw.circle(sp, (20, 83, 45), (ox, oy - 12), 10, 2)
        horn_col = COLOR_GOLD if self.elite else (241, 245, 249)
        pygame.draw.polygon(sp, horn_col, [(ox - 7, oy - 18), (ox - 15, oy - 28), (ox - 3, oy - 20)])
        pygame.draw.polygon(sp, horn_col, [(ox + 7, oy - 18), (ox + 15, oy - 28), (ox + 3, oy - 20)])
        pygame.draw.circle(sp, (254, 226, 226), (ox + f * 3, oy - 12), 2)
        pygame.draw.circle(sp, (239, 68, 68), (ox + f * 3, oy - 12), 1)
        pygame.draw.line(sp, (15, 23, 42), (ox + f * 0, oy - 7), (ox + f * 6, oy - 8), 2)


# --- UI BUTTON ---
class Button:
    def __init__(self, rect, label, hotkey, accent_color):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.hotkey = hotkey
        self.accent_color = accent_color
        self.enabled = True
        self.hovered = False

    def draw(self, surface, font, key_font):
        bg = (34, 48, 76) if (self.enabled and self.hovered) else (22, 31, 51)
        border = self.accent_color if (self.enabled and self.hovered) else (56, 72, 102)
        if not self.enabled:
            bg = (17, 23, 38)
            border = (38, 48, 68)

        pygame.draw.rect(surface, bg, self.rect, border_radius=8)
        pygame.draw.rect(surface, border, self.rect, 2 if self.hovered and self.enabled else 1, border_radius=8)

        pill_w = 34 if len(self.hotkey) > 2 else 24
        pill = pygame.Rect(self.rect.x + 8, self.rect.y + 6, pill_w, self.rect.height - 12)
        pill_col = self.accent_color if self.enabled else (51, 65, 85)
        pygame.draw.rect(surface, pill_col, pill, border_radius=5)
        k_txt = key_font.render(self.hotkey, True, (10, 15, 28) if self.enabled else (100, 116, 139))
        surface.blit(k_txt, k_txt.get_rect(center=pill.center))

        txt_col = COLOR_TEXT if self.enabled else (90, 104, 128)
        l_txt = font.render(self.label, True, txt_col)
        surface.blit(l_txt, (pill.right + 6, self.rect.centery - l_txt.get_height() // 2))


# --- MAIN GAME ENGINE ---
class TacticalGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Tactical Grid Duel")
        self.clock = pygame.time.Clock()
        self.sfx = SoundFX()

        self.title_font = pygame.font.SysFont("Segoe UI,Arial", 22, bold=True)
        self.hdr_font = pygame.font.SysFont("Segoe UI,Arial", 16, bold=True)
        self.font = pygame.font.SysFont("Segoe UI,Arial", 14)
        self.small_font = pygame.font.SysFont("Segoe UI,Arial", 12)
        self.dmg_font = pygame.font.SysFont("Segoe UI,Arial", 20, bold=True)
        self.key_font = pygame.font.SysFont("Segoe UI,Arial", 11, bold=True)
        self.banner_font = pygame.font.SysFont("Segoe UI,Arial", 40, bold=True)
        self.menu_title_font = pygame.font.SysFont("Segoe UI,Arial", 54, bold=True)
        self.menu_sub_font = pygame.font.SysFont("Segoe UI,Arial", 16, bold=True)
        self.screen_mode = "MENU"  # MENU, HOW_TO_PLAY, PLAYING
        self.selected_start_level = 1

        self.max_level = len(LEVELS)
        self.level = 1
        self.board_surface = None
        self.ambient_motes = [
            [random.uniform(0, WINDOW_WIDTH), random.uniform(0, WINDOW_HEIGHT),
             random.uniform(-8, 8), random.uniform(-14, -4), random.uniform(1.0, 2.6),
             random.uniform(0, math.tau)]
            for _ in range(36)
        ]

        self._init_buttons()
        self._init_menu()
        self.reset_game()
        self.screen_mode = "MENU"

    def _bake_board_surface(self, level_cfg):
        """Pre-render stone dungeon tiles styled per level theme for crisp 60 FPS."""
        surf = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        surf.fill(level_cfg["bg"])

        glow = pygame.Surface((BOARD_PX + 80, BOARD_PX + 80), pygame.SRCALPHA)
        pygame.draw.circle(glow, level_cfg["glow"], (BOARD_PX // 2 + 40, BOARD_PX // 2 + 40), BOARD_PX // 2 + 25)
        surf.blit(glow, (BOARD_PAD - 40, BOARD_PAD - 40))

        frame = pygame.Rect(BOARD_PAD - 6, BOARD_PAD - 6, BOARD_PX + 12, BOARD_PX + 12)
        pygame.draw.rect(surf, (24, 34, 54), frame, border_radius=12)
        pygame.draw.rect(surf, level_cfg["pillar_trim"], frame, 2, border_radius=12)

        rng = random.Random(42 + self.level * 17)
        for x in range(GRID_SIZE):
            for y in range(GRID_SIZE):
                rx = BOARD_PAD + x * CELL_SIZE
                ry = BOARD_PAD + y * CELL_SIZE
                base = level_cfg["tile_a"] if (x + y) % 2 == 0 else level_cfg["tile_b"]
                rect = pygame.Rect(rx + 1, ry + 1, CELL_SIZE - 2, CELL_SIZE - 2)
                pygame.draw.rect(surf, base, rect, border_radius=4)

                hi = tuple(min(255, c + 14) for c in base)
                lo = tuple(max(0, c - 14) for c in base)
                pygame.draw.line(surf, hi, (rx + 4, ry + 2), (rx + CELL_SIZE - 5, ry + 2), 1)
                pygame.draw.line(surf, lo, (rx + 4, ry + CELL_SIZE - 2), (rx + CELL_SIZE - 5, ry + CELL_SIZE - 2), 1)

                for _ in range(9):
                    sx = rx + rng.randint(6, CELL_SIZE - 7)
                    sy = ry + rng.randint(6, CELL_SIZE - 7)
                    delta = rng.randint(-8, 8)
                    c = tuple(max(0, min(255, ch + delta)) for ch in base)
                    surf.set_at((sx, sy), c)

        hud_rect = pygame.Rect(BOARD_PX + BOARD_PAD * 2 - 4, BOARD_PAD - 6, HUD_WIDTH - 12, BOARD_PX + 12)
        pygame.draw.rect(surf, COLOR_PANEL, hud_rect, border_radius=12)
        pygame.draw.rect(surf, COLOR_PANEL_BORDER, hud_rect, 2, border_radius=12)
        return surf

    def _init_buttons(self):
        hx = BOARD_PX + BOARD_PAD * 2 + 12
        bw = HUD_WIDTH - 44
        by = 304
        self.btn_attack = Button((hx, by, bw, 34), "Attack Enemy", "A", COLOR_RED)
        self.btn_defend = Button((hx, by + 40, bw, 34), "Shield Stance", "D", COLOR_BLUE)
        self.btn_heal = Button((hx, by + 80, bw, 34), "Heal Potion (3)", "H", COLOR_GREEN)
        self.btn_skip = Button((hx, by + 120, bw, 34), "Skip Move", "SPC", (148, 163, 184))
        w3 = (bw - 12) // 3
        self.btn_restart = Button((hx, WINDOW_HEIGHT - 64, w3 + 10, 34), "Reset", "R", COLOR_GOLD)
        self.btn_mute = Button((hx + w3 + 16, WINDOW_HEIGHT - 64, w3 - 6, 34), "SFX", "M", COLOR_CYAN)
        self.btn_exit = Button((hx + w3 * 2 + 16, WINDOW_HEIGHT - 64, w3 - 4, 34), "Exit", "ESC", COLOR_RED)
        self.buttons = [self.btn_attack, self.btn_defend, self.btn_heal, self.btn_skip, self.btn_restart, self.btn_mute, self.btn_exit]

        # Overlay CTA button for advancing to the next level
        cx = BOARD_PAD + BOARD_PX // 2
        cy = BOARD_PAD + BOARD_PX // 2
        self.btn_next_level = Button((cx - 115, cy + 52, 230, 42), "Next Level", "N", COLOR_GOLD)

    def _init_menu(self):
        """Creates centered main menu buttons and live showcase units."""
        cx = WINDOW_WIDTH // 2
        bw, bh = 276, 44
        start_y = 334
        self.btn_menu_play = Button((cx - bw // 2, start_y, bw, bh), "Play Game", "ENT", COLOR_GOLD)
        self.btn_menu_help = Button((cx - bw // 2, start_y + 56, bw, 42), "How to Play", "I", COLOR_CYAN)
        self.btn_menu_sfx = Button((cx - bw // 2, start_y + 110, bw, 42), "Audio: ON", "M", COLOR_GREEN)
        self.btn_menu_quit = Button((cx - bw // 2, start_y + 164, bw, 42), "Quit Game", "ESC", COLOR_RED)
        self.menu_buttons = [
            self.btn_menu_play, self.btn_menu_help, self.btn_menu_sfx, self.btn_menu_quit,
        ]
        self.btn_help_back = Button((cx - 110, WINDOW_HEIGHT - 106, 220, 42), "Back to Menu", "B", COLOR_GOLD)

        # Animated showcase sprites flanking the menu title
        self.menu_knight = Unit(
            "Knight", "knight", 1, 4, hp=55, attack=16, move_range=3, attack_range=1,
            team="player", color=COLOR_KNIGHT, accent=COLOR_KNIGHT_ACCENT, label="K"
        )
        self.menu_knight.vx, self.menu_knight.vy = cx - 290, 425
        self.menu_knight.facing = 1

        self.menu_archer = Unit(
            "Goblin Archer", "archer", 8, 2, hp=26, attack=9, move_range=3, attack_range=4,
            team="ai", color=COLOR_ARCHER, accent=COLOR_ARCHER_ACCENT, label="A"
        )
        self.menu_archer.vx, self.menu_archer.vy = cx + 265, 385
        self.menu_archer.facing = -1

        self.menu_warlord = Unit(
            "Goblin Warlord", "berserker", 8, 5, hp=42, attack=14, move_range=3, attack_range=1,
            team="ai", color=COLOR_WARLORD, accent=COLOR_WARLORD_ACCENT, label="W", elite=True
        )
        self.menu_warlord.vx, self.menu_warlord.vy = cx + 315, 470
        self.menu_warlord.facing = -1
        self.menu_showcase = [self.menu_knight, self.menu_archer, self.menu_warlord]

    def start_game(self, level_num=1):
        """Starts a fresh match at the chosen level and switches to PLAYING mode."""
        self.sfx.play("level_up")
        self.selected_start_level = level_num
        self.stats = {"dmg_dealt": 0, "dmg_taken": 0, "crits": 0, "total_turns": 0}
        self.potions = 3
        self.knight = Unit(
            "Knight", "knight", 1, 4, hp=55, attack=16, move_range=3, attack_range=1,
            team="player", color=COLOR_KNIGHT, accent=COLOR_KNIGHT_ACCENT, label="K"
        )
        self.load_level(level_num, carry_knight=False)
        self.screen_mode = "PLAYING"

    def _draw_menu(self, frame):
        """Renders the atmospheric main menu page over the dimmed arena backdrop."""
        frame.blit(self.board_surface, (0, 0))
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((7, 11, 21, 214))
        frame.blit(overlay, (0, 0))

        # Drifting ambient motes
        mote_col = self.level_cfg["mote_color"]
        for m in self.ambient_motes:
            alpha = int(55 + 40 * math.sin(m[5]))
            r = max(1, int(m[4]))
            ms = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
            pygame.draw.circle(ms, (*mote_col, alpha), (r + 1, r + 1), r)
            frame.blit(ms, (int(m[0]), int(m[1])))

        cx = WINDOW_WIDTH // 2

        # Outer ornamental frame
        panel_rect = pygame.Rect(cx - 200, 304, 400, 270)
        pygame.draw.rect(frame, (15, 23, 40), panel_rect, border_radius=14)
        pygame.draw.rect(frame, (58, 76, 112), panel_rect, 2, border_radius=14)

        # Title kicker, shadow, main heading & gold rule
        kicker = self.menu_sub_font.render("TURN-BASED TACTICAL STRATEGY", True, COLOR_CYAN)
        frame.blit(kicker, kicker.get_rect(center=(cx, 128)))

        shadow = self.menu_title_font.render("TACTICAL GRID DUEL", True, (4, 8, 16))
        title = self.menu_title_font.render("TACTICAL GRID DUEL", True, COLOR_TEXT)
        frame.blit(shadow, shadow.get_rect(center=(cx + 3, 181)))
        frame.blit(title, title.get_rect(center=(cx, 178)))

        pygame.draw.line(frame, COLOR_GOLD, (cx - 160, 218), (cx + 160, 218), 3)
        sub = self.font.render("A* Pathfinding  •  BFS Reachability  •  2 Themed Arenas", True, COLOR_TEXT_MUTED)
        frame.blit(sub, sub.get_rect(center=(cx, 244)))

        # Live animated showcase sprites flanking the menu panel
        for u in self.menu_showcase:
            glow = pygame.Surface((110, 44), pygame.SRCALPHA)
            pygame.draw.ellipse(glow, (*u.color, 55), (0, 0, 110, 44))
            frame.blit(glow, (int(u.vx - 55), int(u.vy + 2)))
            u.draw_shadow(frame)
            u.draw(frame)
        k_lbl = self.key_font.render("KNIGHT (YOU)", True, COLOR_KNIGHT_ACCENT)
        frame.blit(k_lbl, k_lbl.get_rect(center=(int(self.menu_knight.vx), int(self.menu_knight.vy + 42))))
        e_lbl = self.key_font.render("GOBLIN HORDE", True, COLOR_BERSERKER_ACCENT)
        frame.blit(e_lbl, e_lbl.get_rect(center=(int((self.menu_archer.vx + self.menu_warlord.vx) // 2), int(self.menu_warlord.vy + 42))))

        # Menu buttons
        self.btn_menu_sfx.label = "Audio: OFF" if self.sfx.muted else "Audio: ON"
        for btn in self.menu_buttons:
            btn.draw(frame, self.font, self.key_font)

        # Footer hint
        foot = self.small_font.render("Press ENTER to Play  •  I for How to Play  •  TAB in-game for Menu  •  ESC to Quit", True, COLOR_TEXT_MUTED)
        frame.blit(foot, foot.get_rect(center=(cx, WINDOW_HEIGHT - 36)))
        pygame.display.flip()

    def _draw_how_to_play(self, frame):
        """Renders a clean instructions & mechanics overlay accessible from the menu."""
        frame.blit(self.board_surface, (0, 0))
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((7, 11, 21, 228))
        frame.blit(overlay, (0, 0))

        cx = WINDOW_WIDTH // 2
        card = pygame.Rect(cx - 320, 74, 640, WINDOW_HEIGHT - 148)
        pygame.draw.rect(frame, (17, 25, 42), card, border_radius=14)
        pygame.draw.rect(frame, COLOR_PANEL_BORDER, card, 2, border_radius=14)

        hdr = self.title_font.render("HOW TO PLAY", True, COLOR_GOLD)
        frame.blit(hdr, hdr.get_rect(center=(cx, 114)))
        pygame.draw.line(frame, COLOR_GOLD, (cx - 100, 138), (cx + 100, 138), 2)

        sections = [
            ("CONTROLS", COLOR_CYAN, [
                "Left Click a blue tile  —  Move Knight along the previewed A* path",
                "SPACE  —  Skip movement phase and go straight to Action Phase",
                "A  or Click Enemy  —  Melee strike (22% Crit for 1.5x damage)",
                "D  —  Shield Stance (-50% incoming damage for 1 turn)",
                "H  —  Drink Heal Potion (+18 HP; 3 starting potions)",
                "TAB  —  Return to Main Menu   •   R  —  Reset   •   M  —  Mute   •   ESC/Q  —  Exit",
            ]),
            ("COMBAT & AI MECHANICS", COLOR_GREEN, [
                "Single-Round Stun  —  Striking an enemy stuns it so it skips attacking that round",
                "Goblin Archer / Sniper  —  Fire ranged arrows with line-of-sight checks & kite away",
                "Berserker / Warlord  —  Rush melee range and enter Blood Rage (+3 ATK) at <= 50% HP",
                "Level Progression  —  Clear Level 1 to earn +20 HP rest heal & +1 Potion for Level 2",
            ]),
        ]
        y = 166
        for sec_title, sec_col, lines in sections:
            st = self.hdr_font.render(sec_title, True, sec_col)
            frame.blit(st, (card.x + 36, y))
            y += 30
            for ln in lines:
                ls = self.font.render("•  " + ln, True, COLOR_TEXT)
                frame.blit(ls, (card.x + 42, y))
                y += 28
            y += 18

        self.btn_help_back.draw(frame, self.hdr_font, self.key_font)
        pygame.display.flip()

    def reset_game(self):
        """Starts a fresh run from Level 1."""
        self.stats = {"dmg_dealt": 0, "dmg_taken": 0, "crits": 0, "total_turns": 0}
        self.potions = 3
        self.knight = Unit(
            "Knight", "knight", 1, 4, hp=55, attack=16, move_range=3, attack_range=1,
            team="player", color=COLOR_KNIGHT, accent=COLOR_KNIGHT_ACCENT, label="K"
        )
        self.load_level(1, carry_knight=False)

    def load_level(self, level_num, carry_knight=True):
        """Loads the specified level configuration and spawns units cleanly."""
        self.level = level_num
        self.level_cfg = LEVELS[level_num]
        self.obstacles = set(self.level_cfg["obstacles"])
        self.board_surface = self._bake_board_surface(self.level_cfg)
        pygame.display.set_caption(f"Tactical Grid Duel — Level {level_num}: {self.level_cfg['name']}")

        kx, ky = self.level_cfg["knight_spawn"]
        if carry_knight:
            # Reward player between stages with a partial rest heal and an extra potion
            rest_heal = min(20, self.knight.max_hp - self.knight.hp)
            self.knight.hp += rest_heal
            self.knight.display_hp = float(self.knight.hp)
            self.potions += 1
            self.knight.x, self.knight.y = kx, ky
            self.knight.is_defending = False
            self.knight.facing = 1
            self.knight.offset_x = 0.0
            self.knight.offset_y = 0.0
            self.knight.recoil_vx = 0.0
            self.knight.recoil_vy = 0.0
            self.knight.snap_to_grid()
        else:
            rest_heal = 0
            self.knight.x, self.knight.y = kx, ky
            self.knight.snap_to_grid()

        self.goblins = [
            Unit(
                e["name"], e["role"], e["x"], e["y"],
                hp=e["hp"], attack=e["attack"],
                move_range=e["move_range"], attack_range=e["attack_range"],
                team="ai", color=e["color"], accent=e["accent"],
                label=e["label"], elite=e["elite"],
            )
            for e in self.level_cfg["enemies"]
        ]
        self.all_units = [self.knight] + self.goblins

        self.turn_state = "PLAYER_MOVE"
        self.turn_number = 1
        self.winner = None

        self.particles = []
        self.floating_texts = []
        self.slashes = []
        self.rings = []
        self.projectiles = []
        self.anim_queue = deque()
        self.active_anim = None

        self.time = 0.0
        self.hitstop = 0.0
        self.shake_power = 0.0
        self.hover_cell = None
        self.hover_path = []

        self.valid_moves = self.get_valid_moves(self.knight)
        self.logs = []
        self.add_log(f"Level {level_num}: {self.level_cfg['name']}", COLOR_GOLD)
        if carry_knight:
            px, py = grid_to_screen(kx, ky)
            self.rings.append(RingPulse(px, py, COLOR_GREEN, max_radius=62, duration=0.55))
            self.floating_texts.append(FloatingText(px, py - 28, f"+{rest_heal} HP  +1 POT", COLOR_GREEN, scale=0.95))
            self.add_log(f"Rested: +{rest_heal} HP & +1 Potion!", COLOR_GREEN)
        else:
            self.add_log("Click a blue tile to move.", COLOR_BLUE)

    def advance_to_next_level(self):
        if self.level < self.max_level:
            self.sfx.play("level_up")
            self.load_level(self.level + 1, carry_knight=True)

    def add_log(self, text, color=COLOR_TEXT_MUTED):
        self.logs.append((text, color))
        if len(self.logs) > 6:
            self.logs.pop(0)

    def add_shake(self, power):
        self.shake_power = min(18.0, self.shake_power + power)

    def spawn_burst(self, x, y, color, count=14, speed=(60, 210), size=(2, 5), gravity=320.0, floor_y=None):
        for _ in range(count):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(*speed)
            vx = math.cos(ang) * spd
            vy = math.sin(ang) * spd - random.uniform(10, 60)
            self.particles.append(
                Particle(x, y, vx, vy, color, random.uniform(*size), random.uniform(0.28, 0.62), gravity=gravity, floor_y=floor_y)
            )

    def is_obstacle(self, x, y):
        return (x, y) in self.obstacles

    def get_unit_at(self, x, y):
        for u in self.all_units:
            if u.is_alive() and u.x == x and u.y == y:
                return u
        return None

    def has_line_of_sight(self, x0, y0, x1, y1):
        steps = max(abs(x1 - x0), abs(y1 - y0)) * 2
        if steps == 0:
            return True
        for i in range(1, steps):
            t = i / steps
            cx = int(round(lerp(x0, x1, t)))
            cy = int(round(lerp(y0, y1, t)))
            if (cx, cy) != (x0, y0) and (cx, cy) != (x1, y1) and self.is_obstacle(cx, cy):
                return False
        return True

    def get_valid_moves(self, unit):
        visited = {(unit.x, unit.y): 0}
        queue = deque([(unit.x, unit.y, 0)])
        valid = []
        while queue:
            cx, cy, dist = queue.popleft()
            if dist > 0:
                valid.append((cx, cy))
            if dist >= unit.move_range:
                continue
            for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                if 0 <= nx < GRID_SIZE and 0 <= ny < GRID_SIZE:
                    if (nx, ny) in visited or self.is_obstacle(nx, ny):
                        continue
                    if self.get_unit_at(nx, ny) is not None:
                        continue
                    visited[(nx, ny)] = dist + 1
                    queue.append((nx, ny, dist + 1))
        return valid

    def find_path_astar(self, start, target):
        open_set = [(abs(start[0] - target[0]) + abs(start[1] - target[1]), 0, start[0], start[1], None)]
        closed = set()
        while open_set:
            open_set.sort(key=lambda item: item[0])
            current = open_set.pop(0)
            f, g, cx, cy, parent = current
            if (cx, cy) == target:
                path = []
                node = current
                while node[4] is not None:
                    path.append((node[2], node[3]))
                    node = node[4]
                return path[::-1]
            if (cx, cy) in closed:
                continue
            closed.add((cx, cy))
            for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                if 0 <= nx < GRID_SIZE and 0 <= ny < GRID_SIZE:
                    if self.is_obstacle(nx, ny) or (nx, ny) in closed:
                        continue
                    if self.get_unit_at(nx, ny) is not None and (nx, ny) != target:
                        continue
                    ng = g + 1
                    nh = abs(nx - target[0]) + abs(ny - target[1])
                    open_set.append((ng + nh, ng, nx, ny, current))
        return []

    def get_enemies_in_range(self, unit):
        targets = []
        enemies = self.goblins if unit.team == "player" else [self.knight]
        for e in enemies:
            if not e.is_alive():
                continue
            dist = abs(unit.x - e.x) + abs(unit.y - e.y)
            if 1 <= dist <= unit.attack_range:
                if unit.attack_range == 1 or self.has_line_of_sight(unit.x, unit.y, e.x, e.y):
                    targets.append(e)
        return targets

    # --- ANIMATION QUEUE BUILDERS ---
    def queue_move_anim(self, unit, path, on_done=None):
        state = {
            "type": "move", "unit": unit, "path": list(path), "idx": 0, "t": 0.0,
            "from_xy": grid_to_screen(unit.x, unit.y), "on_done": on_done,
        }
        self.anim_queue.append(state)

    def queue_melee_anim(self, attacker, defender, is_crit=False, on_done=None):
        state = {
            "type": "melee", "attacker": attacker, "defender": defender,
            "is_crit": is_crit, "t": 0.0, "impacted": False,
            "origin": grid_to_screen(attacker.x, attacker.y),
            "target_xy": grid_to_screen(defender.x, defender.y),
            "on_done": on_done,
        }
        self.anim_queue.append(state)

    def queue_ranged_anim(self, attacker, defender, on_done=None):
        state = {
            "type": "ranged", "attacker": attacker, "defender": defender,
            "t": 0.0, "fired": False, "on_done": on_done,
        }
        self.anim_queue.append(state)

    def queue_pause(self, duration, callback=None):
        self.anim_queue.append({"type": "pause", "t": 0.0, "duration": duration, "on_done": callback})

    def apply_damage(self, attacker, defender, base_dmg, is_crit=False):
        dmg = int(round(base_dmg * (1.5 if is_crit else 1.0)))
        blocked = False
        if defender.is_defending:
            dmg = max(1, dmg // 2)
            blocked = True

        defender.hp = max(0, defender.hp - dmg)
        ax, ay = grid_to_screen(attacker.x, attacker.y)
        dx, dy = grid_to_screen(defender.x, defender.y)
        defender.apply_recoil(dx - ax, dy - ay, strength=260.0 if is_crit else 175.0)

        if attacker.team == "player":
            self.stats["dmg_dealt"] += dmg
            if is_crit:
                self.stats["crits"] += 1
        else:
            self.stats["dmg_taken"] += dmg

        if is_crit:
            self.sfx.play("crit")
            self.hitstop = 0.065
            self.add_shake(11.0)
            self.spawn_burst(dx, dy, COLOR_GOLD, count=22, speed=(90, 270), size=(3, 6), floor_y=dy + 16)
            self.rings.append(RingPulse(dx, dy, COLOR_GOLD, max_radius=62, duration=0.40))
            self.floating_texts.append(FloatingText(dx, dy - 26, f"CRIT -{dmg}!", COLOR_GOLD, scale=1.22))
            self.add_log(f"CRITICAL! {attacker.name} dealt {dmg} DMG!", COLOR_GOLD)
        elif blocked:
            self.sfx.play("defend")
            self.hitstop = 0.04
            self.add_shake(4.5)
            self.spawn_burst(dx, dy, COLOR_CYAN, count=14, speed=(60, 170), size=(2, 4), floor_y=dy + 16)
            self.rings.append(RingPulse(dx, dy, COLOR_CYAN, max_radius=50, duration=0.35))
            self.floating_texts.append(FloatingText(dx, dy - 22, f"BLOCKED -{dmg}", COLOR_CYAN, scale=1.0))
            self.add_log(f"{defender.name} blocked! Took {dmg} DMG.", COLOR_CYAN)
        else:
            self.sfx.play("hit")
            self.hitstop = 0.042
            self.add_shake(6.5)
            burst_col = COLOR_RED if defender.team == "player" else (253, 186, 116)
            self.spawn_burst(dx, dy, burst_col, count=15, speed=(70, 200), size=(2, 5), floor_y=dy + 16)
            self.floating_texts.append(FloatingText(dx, dy - 22, f"-{dmg}", COLOR_RED, scale=1.05))
            self.add_log(f"{attacker.name} hit {defender.name} for {dmg}!", COLOR_RED if attacker.team == "ai" else COLOR_TEXT)

        # Player strikes stun the hit enemy so it cannot strike back this round
        if attacker.team == "player" and defender.is_alive():
            defender.stunned = True
            self.floating_texts.append(FloatingText(dx, dy - 44, "STUNNED!", COLOR_GOLD, scale=0.88))
            self.add_log(f"{defender.name} is stunned this round!", COLOR_GOLD)

        # Berserker / Warlord enrage trigger below 50% HP
        if defender.role == "berserker" and defender.is_alive() and not defender.enraged and defender.hp <= defender.max_hp * 0.5:
            defender.enraged = True
            defender.attack += 3
            self.rings.append(RingPulse(dx, dy, COLOR_RED, max_radius=60, duration=0.5))
            self.floating_texts.append(FloatingText(dx, dy - 42, "ENRAGED!", COLOR_RED, scale=1.05))
            self.add_log(f"{defender.name} enters RAGE (+3 ATK)!", COLOR_RED)

        if not defender.is_alive():
            self.sfx.play("death")
            self.add_shake(12.0)
            self.spawn_burst(dx, dy, defender.color, count=30, speed=(60, 250), size=(3, 7), floor_y=dy + 18)
            self.rings.append(RingPulse(dx, dy, defender.accent, max_radius=72, duration=0.55))
            self.add_log(f"{defender.name} was defeated!", COLOR_GOLD if defender.team == "ai" else COLOR_RED)

    def check_game_over(self):
        if not self.knight.is_alive():
            self.turn_state = "GAME_OVER"
            self.winner = "ai"
            self.stats["total_turns"] += self.turn_number
            self.sfx.play("defeat")
            self.add_log("DEFEAT! The Knight has fallen.", COLOR_RED)
            return True
        if not any(g.is_alive() for g in self.goblins):
            self.stats["total_turns"] += self.turn_number
            if self.level < self.max_level:
                self.turn_state = "LEVEL_CLEAR"
                self.winner = "player"
                self.sfx.play("level_up")
                self.add_log(f"LEVEL {self.level} CLEARED! Press N for next!", COLOR_GOLD)
            else:
                self.turn_state = "GAME_OVER"
                self.winner = "player"
                self.sfx.play("victory")
                self.add_log("GRAND VICTORY! Dungeon cleared!", COLOR_GOLD)
            return True
        return False

    # --- PLAYER ACTIONS ---
    def player_move_to(self, tx, ty):
        if self.turn_state != "PLAYER_MOVE" or (tx, ty) not in self.valid_moves:
            return
        path = self.find_path_astar((self.knight.x, self.knight.y), (tx, ty))
        if not path:
            return
        self.turn_state = "ANIMATING"
        self.valid_moves = []
        self.hover_path = []

        def finish_move():
            self.turn_state = "PLAYER_ACTION"
            in_range = self.get_enemies_in_range(self.knight)
            if in_range:
                self.add_log(f"Moved to ({tx},{ty}). Attack (A) or click!", COLOR_GOLD)
            else:
                self.add_log(f"Moved to ({tx},{ty}). Press D or H.", COLOR_TEXT_MUTED)

        self.queue_move_anim(self.knight, path, on_done=finish_move)

    def player_attack(self, target=None):
        if self.turn_state != "PLAYER_ACTION":
            return
        targets = self.get_enemies_in_range(self.knight)
        if not targets:
            self.add_log("No enemy in melee range!", COLOR_TEXT_MUTED)
            return
        if target is None or target not in targets:
            target = min(targets, key=lambda g: g.hp)
        self.turn_state = "ANIMATING"
        is_crit = random.random() < 0.22

        def after_attack():
            if not self.check_game_over():
                self.start_ai_turn()

        self.queue_melee_anim(self.knight, target, is_crit=is_crit, on_done=after_attack)

    def player_defend(self):
        if self.turn_state != "PLAYER_ACTION":
            return
        self.knight.is_defending = True
        kx, ky = grid_to_screen(self.knight.x, self.knight.y)
        self.sfx.play("defend")
        self.rings.append(RingPulse(kx, ky, COLOR_CYAN, max_radius=58, duration=0.45))
        self.spawn_burst(kx, ky, COLOR_CYAN, count=14, speed=(40, 120), size=(2, 4), gravity=-40.0)
        self.floating_texts.append(FloatingText(kx, ky - 24, "SHIELD UP", COLOR_CYAN, scale=0.95))
        self.add_log("Knight raises shield (-50% DMG).", COLOR_CYAN)
        self.turn_state = "ANIMATING"
        self.queue_pause(0.32, self.start_ai_turn)

    def player_heal(self):
        if self.turn_state != "PLAYER_ACTION":
            return
        if self.potions <= 0:
            self.add_log("No Heal Potions left!", COLOR_RED)
            return
        self.potions -= 1
        healed = min(18, self.knight.max_hp - self.knight.hp)
        self.knight.hp += healed
        kx, ky = grid_to_screen(self.knight.x, self.knight.y)
        self.sfx.play("heal")
        self.rings.append(RingPulse(kx, ky, COLOR_GREEN, max_radius=56, duration=0.48))
        self.spawn_burst(kx, ky, COLOR_GREEN, count=18, speed=(35, 110), size=(2, 5), gravity=-95.0)
        self.floating_texts.append(FloatingText(kx, ky - 26, f"+{healed} HP", COLOR_GREEN, scale=1.08))
        self.add_log(f"Drank potion: +{healed} HP ({self.potions} left).", COLOR_GREEN)
        self.turn_state = "ANIMATING"
        self.queue_pause(0.35, self.start_ai_turn)

    # --- AI TURN (ROLE-AWARE TACTICAL SCORING + A*) ---
    def _choose_ai_destination(self, goblin):
        moves = self.get_valid_moves(goblin) + [(goblin.x, goblin.y)]
        best_cell = (goblin.x, goblin.y)
        best_score = -1e9
        for mx, my in moves:
            dist = abs(mx - self.knight.x) + abs(my - self.knight.y)
            if goblin.role == "archer":
                has_los = self.has_line_of_sight(mx, my, self.knight.x, self.knight.y)
                if 2 <= dist <= goblin.attack_range and has_los:
                    score = 100.0 - abs(dist - 3.0) * 6.0
                elif dist == 1:
                    score = -20.0
                else:
                    score = -dist * 3.0 + (20.0 if has_los else 0.0)
            else:
                score = -dist * 10.0 + (35.0 if dist == 1 else 0.0)
            score += random.uniform(-0.2, 0.2)
            if score > best_score:
                best_score = score
                best_cell = (mx, my)
        return best_cell

    def start_ai_turn(self):
        if self.check_game_over():
            return
        self.turn_state = "ANIMATING"
        living = [g for g in self.goblins if g.is_alive()]

        def run_next_goblin(idx):
            if self.check_game_over():
                return
            if idx >= len(living):
                self.knight.is_defending = False
                self.turn_number += 1
                self.turn_state = "PLAYER_MOVE"
                self.valid_moves = self.get_valid_moves(self.knight)
                self.add_log(f"--- Turn {self.turn_number}: Your move! ---", COLOR_BLUE)
                return

            g = living[idx]
            if g.stunned:
                g.stunned = False
                gx, gy = grid_to_screen(g.x, g.y)
                self.floating_texts.append(FloatingText(gx, gy - 26, "STUNNED!", COLOR_GOLD, scale=0.92))
                self.add_log(f"{g.name} is stunned — skips strike!", COLOR_GOLD)
                self.queue_pause(0.32, lambda: run_next_goblin(idx + 1))
                return

            dest = self._choose_ai_destination(g)
            path = self.find_path_astar((g.x, g.y), dest) if dest != (g.x, g.y) else []

            def after_g_move():
                dist = abs(g.x - self.knight.x) + abs(g.y - self.knight.y)
                can_attack = (1 <= dist <= g.attack_range) and (
                    g.attack_range == 1 or self.has_line_of_sight(g.x, g.y, self.knight.x, self.knight.y)
                )
                if can_attack and self.knight.is_alive():
                    if g.role == "archer":
                        self.queue_ranged_anim(g, self.knight, on_done=lambda: self.queue_pause(0.18, lambda: run_next_goblin(idx + 1)))
                    else:
                        is_crit = (g.enraged or g.elite) and random.random() < 0.22
                        self.queue_melee_anim(g, self.knight, is_crit=is_crit, on_done=lambda: self.queue_pause(0.18, lambda: run_next_goblin(idx + 1)))
                else:
                    self.queue_pause(0.14, lambda: run_next_goblin(idx + 1))

            if path:
                self.queue_move_anim(g, path, on_done=after_g_move)
            else:
                after_g_move()

        run_next_goblin(0)

    # --- UPDATE LOOP ---
    def update(self, dt):
        self.time += dt

        for m in self.ambient_motes:
            m[0] += m[2] * dt
            m[1] += m[3] * dt
            m[5] += dt * 1.5
            if m[1] < -10:
                m[1] = WINDOW_HEIGHT + 10
                m[0] = random.uniform(0, WINDOW_WIDTH)
            if m[0] < -10:
                m[0] = WINDOW_WIDTH + 10
            elif m[0] > WINDOW_WIDTH + 10:
                m[0] = -10

        for u in self.menu_showcase:
            u.bob_phase += dt * 3.1

        if self.screen_mode != "PLAYING":
            return

        self.shake_power = max(0.0, self.shake_power - dt * 32.0)

        if self.hitstop > 0:
            self.hitstop = max(0.0, self.hitstop - dt)
            return

        for u in self.all_units:
            u.update(dt)

        self.particles = [p for p in self.particles if p.update(dt)]
        self.floating_texts = [t for t in self.floating_texts if t.update(dt)]
        self.slashes = [s for s in self.slashes if s.update(dt)]
        self.rings = [r for r in self.rings if r.update(dt)]
        self.projectiles = [pr for pr in self.projectiles if pr.update(dt)]

        if self.active_anim is None and self.anim_queue:
            self.active_anim = self.anim_queue.popleft()

        if self.active_anim:
            done = self._step_animation(self.active_anim, dt)
            if done:
                cb = self.active_anim.get("on_done")
                self.active_anim = None
                if cb:
                    cb()

        can_act = self.turn_state == "PLAYER_ACTION"
        self.btn_attack.enabled = can_act and len(self.get_enemies_in_range(self.knight)) > 0
        self.btn_defend.enabled = can_act
        self.btn_heal.enabled = can_act and self.potions > 0
        self.btn_heal.label = f"Heal Potion ({self.potions})"
        self.btn_skip.enabled = self.turn_state == "PLAYER_MOVE"
        self.btn_mute.label = "Muted" if self.sfx.muted else "SFX"

    def _step_animation(self, anim, dt):
        kind = anim["type"]
        if kind == "pause":
            anim["t"] += dt
            return anim["t"] >= anim["duration"]

        if kind == "move":
            u = anim["unit"]
            step_dur = 0.17
            anim["t"] += dt
            t = min(1.0, anim["t"] / step_dur)
            gx, gy = anim["path"][anim["idx"]]
            tx, ty = grid_to_screen(gx, gy)
            sx, sy = anim["from_xy"]

            if tx != sx:
                u.facing = 1 if tx > sx else -1

            et = ease_in_out_quad(t)
            u.vx = lerp(sx, tx, et)
            u.vy = lerp(sy, ty, et)
            u.hop_z = math.sin(t * math.pi) * 20.0
            u.scale_x = 0.88 + 0.20 * abs(t - 0.5) * 2
            u.scale_y = 1.15 - 0.25 * abs(t - 0.5) * 2

            if t >= 1.0:
                u.x, u.y = gx, gy
                u.snap_to_grid()
                u.hop_z = 0.0
                u.scale_x, u.scale_y = 1.16, 0.84
                self.sfx.play("step")
                self.spawn_burst(tx, ty + 14, (148, 163, 184), count=5, speed=(22, 70), size=(2, 4), gravity=120.0)
                anim["idx"] += 1
                anim["t"] = 0.0
                anim["from_xy"] = (tx, ty)
                return anim["idx"] >= len(anim["path"])
            return False

        if kind == "melee":
            atk, dfn = anim["attacker"], anim["defender"]
            ox, oy = anim["origin"]
            tx, ty = anim["target_xy"]
            if tx != ox:
                atk.facing = 1 if tx > ox else -1

            total_dur = 0.34
            anim["t"] += dt
            t = min(1.0, anim["t"] / total_dur)

            if t < 0.25:
                p = t / 0.25
                atk.vx = lerp(ox, ox - (tx - ox) * 0.16, p)
                atk.vy = lerp(oy, oy - (ty - oy) * 0.16, p)
                atk.scale_x, atk.scale_y = 1.0 - 0.12 * p, 1.0 + 0.12 * p
            elif t < 0.52:
                p = ease_out_cubic((t - 0.25) / 0.27)
                atk.vx = lerp(ox - (tx - ox) * 0.16, ox + (tx - ox) * 0.62, p)
                atk.vy = lerp(oy - (ty - oy) * 0.16, oy + (ty - oy) * 0.62, p)
                atk.hop_z = math.sin(p * math.pi) * 14.0
                if p > 0.72 and not anim["impacted"]:
                    anim["impacted"] = True
                    ang = math.atan2(ty - oy, tx - ox)
                    slash_col = COLOR_GOLD if anim["is_crit"] else atk.accent
                    self.sfx.play("slash")
                    self.slashes.append(SlashEffect(tx, ty, ang, slash_col, radius=42))
                    self.apply_damage(atk, dfn, atk.attack, is_crit=anim["is_crit"])
            else:
                p = ease_out_cubic((t - 0.52) / 0.48)
                atk.vx = lerp(ox + (tx - ox) * 0.62, ox, p)
                atk.vy = lerp(oy + (ty - oy) * 0.62, oy, p)
                atk.hop_z = 0.0

            if t >= 1.0:
                atk.snap_to_grid()
                atk.hop_z = 0.0
                return True
            return False

        if kind == "ranged":
            atk, dfn = anim["attacker"], anim["defender"]
            ax, ay = grid_to_screen(atk.x, atk.y)
            tx, ty = grid_to_screen(dfn.x, dfn.y)
            if tx != ax:
                atk.facing = 1 if tx > ax else -1
            anim["t"] += dt
            if not anim["fired"]:
                anim["fired"] = True
                self.sfx.play("bow")
                atk.scale_x, atk.scale_y = 0.88, 1.12
                self.projectiles.append(
                    ArrowProjectile(
                        (ax + atk.facing * 14, ay - 6),
                        (tx, ty - 4),
                        color=atk.accent,
                        duration=0.34,
                        arc_height=48,
                        on_hit=lambda: self.apply_damage(atk, dfn, atk.attack, is_crit=False),
                    )
                )
            return anim["t"] >= 0.42

        return True

    # --- RENDERING ---
    def _draw_obstacles(self, surface):
        cfg = self.level_cfg
        for ox, oy in self.obstacles:
            rx = BOARD_PAD + ox * CELL_SIZE + 4
            ry = BOARD_PAD + oy * CELL_SIZE + 4
            w = CELL_SIZE - 8
            h = CELL_SIZE - 8

            sh = pygame.Surface((w + 10, h + 10), pygame.SRCALPHA)
            pygame.draw.rect(sh, (4, 8, 16, 115), (6, 8, w, h), border_radius=8)
            surface.blit(sh, (rx, ry))

            pygame.draw.rect(surface, cfg["pillar_side"], (rx, ry + 8, w, h - 6), border_radius=7)
            cap = pygame.Rect(rx, ry - 4, w, h - 6)
            pygame.draw.rect(surface, cfg["pillar_top"], cap, border_radius=7)
            pygame.draw.rect(surface, cfg["pillar_trim"], cap.inflate(-6, -6), 1, border_radius=5)
            pygame.draw.line(surface, (203, 213, 225), (rx + 8, ry - 2), (rx + w - 8, ry - 2), 2)
            if (ox + oy) % 2 == 0:
                pygame.draw.circle(surface, cfg["moss_a"], (rx + 14, ry + 8), 5)
                pygame.draw.circle(surface, cfg["moss_b"], (rx + 18, ry + 11), 3)

    def _draw_overlays(self, surface):
        pulse = 0.5 + 0.5 * math.sin(self.time * 4.5)

        if self.turn_state == "PLAYER_MOVE":
            for mx, my in self.valid_moves:
                rx = BOARD_PAD + mx * CELL_SIZE + 3
                ry = BOARD_PAD + my * CELL_SIZE + 3
                s = pygame.Surface((CELL_SIZE - 6, CELL_SIZE - 6), pygame.SRCALPHA)
                is_hov = (mx, my) == self.hover_cell
                fill_alpha = 118 if is_hov else int(48 + 26 * pulse)
                border_alpha = 235 if is_hov else 140
                pygame.draw.rect(s, (59, 130, 246, fill_alpha), (0, 0, CELL_SIZE - 6, CELL_SIZE - 6), border_radius=6)
                pygame.draw.rect(s, (147, 197, 253, border_alpha), (0, 0, CELL_SIZE - 6, CELL_SIZE - 6), 2, border_radius=6)
                surface.blit(s, (rx, ry))

            if len(self.hover_path) > 0:
                pts = [grid_to_screen(self.knight.x, self.knight.y)] + [grid_to_screen(px, py) for px, py in self.hover_path]
                pygame.draw.lines(surface, (191, 219, 254), False, pts, 3)
                pygame.draw.circle(surface, (255, 255, 255), pts[-1], 6, 2)

        if self.turn_state == "PLAYER_ACTION":
            targets = self.get_enemies_in_range(self.knight)
            for t in targets:
                tx, ty = grid_to_screen(t.x, t.y)
                rad = int(28 + 4 * pulse)
                s = pygame.Surface((rad * 2 + 8, rad * 2 + 8), pygame.SRCALPHA)
                pygame.draw.circle(s, (248, 113, 113, 195), (rad + 4, rad + 4), rad, 3)
                surface.blit(s, (tx - rad - 4, ty - rad - 4))
                if self.hover_cell == (t.x, t.y):
                    hint = self.small_font.render(f"CLICK: {self.knight.attack} DMG", True, COLOR_GOLD)
                    surface.blit(hint, (tx - hint.get_width() // 2, ty + 28))

        if self.knight.is_alive() and self.turn_state in ("PLAYER_MOVE", "PLAYER_ACTION"):
            kx, ky = self.knight.vx, self.knight.vy + 14
            rx = int(22 + 2 * pulse)
            ry = int(10 + 1 * pulse)
            pygame.draw.ellipse(surface, (96, 165, 250), (int(kx - rx), int(ky - ry), rx * 2, ry * 2), 2)

    def _draw_hud(self, surface):
        hx = BOARD_PX + BOARD_PAD * 2 + 12
        hw = HUD_WIDTH - 44

        # Header + Level & Turn Badges
        title = self.title_font.render("TACTICAL DUEL", True, COLOR_TEXT)
        surface.blit(title, (hx, 22))

        lvl_badge = pygame.Rect(hx + hw - 134, 24, 54, 22)
        pygame.draw.rect(surface, COLOR_PANEL_LIGHT, lvl_badge, border_radius=11)
        pygame.draw.rect(surface, COLOR_CYAN, lvl_badge, 1, border_radius=11)
        l_txt = self.key_font.render(f"LVL {self.level}/{self.max_level}", True, COLOR_CYAN)
        surface.blit(l_txt, l_txt.get_rect(center=lvl_badge.center))

        badge_rect = pygame.Rect(hx + hw - 74, 24, 74, 22)
        pygame.draw.rect(surface, COLOR_PANEL_LIGHT, badge_rect, border_radius=11)
        pygame.draw.rect(surface, COLOR_PANEL_BORDER, badge_rect, 1, border_radius=11)
        b_txt = self.key_font.render(f"TURN {self.turn_number}", True, COLOR_GOLD)
        surface.blit(b_txt, b_txt.get_rect(center=badge_rect.center))

        phase_map = {
            "PLAYER_MOVE": (f"{self.level_cfg['name']} — Move", COLOR_BLUE),
            "PLAYER_ACTION": ("ACTION PHASE — A / D / H", COLOR_GOLD),
            "ANIMATING": ("ENEMY / ACTION...", COLOR_CYAN),
            "LEVEL_CLEAR": ("STAGE CLEAR — Press N!", COLOR_GOLD),
            "GAME_OVER": ("MATCH OVER", COLOR_RED if self.winner == "ai" else COLOR_GREEN),
        }
        p_text, p_col = phase_map.get(self.turn_state, ("", COLOR_TEXT))
        p_surf = self.small_font.render(p_text, True, p_col)
        surface.blit(p_surf, (hx, 52))

        # Dynamic unit cards (comfortably fits 3 units in Level 1 and 4 units in Level 2)
        y_off = 76
        card_h = 49 if len(self.all_units) >= 4 else 58
        card_gap = 6 if len(self.all_units) >= 4 else 10
        for u in self.all_units:
            card = pygame.Rect(hx, y_off, hw, card_h)
            pygame.draw.rect(surface, (23, 33, 54) if u.is_alive() else (15, 20, 32), card, border_radius=8)
            border_c = u.color if u.is_alive() else (40, 50, 68)
            pygame.draw.rect(surface, border_c, card, 1, border_radius=8)

            pygame.draw.circle(surface, border_c, (card.x + 19, card.centery), 11)
            lbl = self.font.render(u.label, True, (255, 255, 255))
            surface.blit(lbl, lbl.get_rect(center=(card.x + 19, card.centery)))

            status = "DEFEATED" if not u.is_alive() else ("STUN" if u.stunned else ("SHIELD" if u.is_defending else ("RAGE" if u.enraged else f"ATK {u.attack}")))
            name_surf = self.font.render(u.name, True, COLOR_TEXT if u.is_alive() else (100, 116, 139))
            surface.blit(name_surf, (card.x + 38, card.y + 6))
            st_col = COLOR_GOLD if u.stunned else (COLOR_CYAN if u.is_defending else (COLOR_RED if u.enraged else COLOR_TEXT_MUTED))
            st_surf = self.small_font.render(status, True, st_col)
            surface.blit(st_surf, (card.right - st_surf.get_width() - 10, card.y + 8))

            bar_x, bar_y, bar_w, bar_h = card.x + 38, card.bottom - 18, hw - 48, 10
            pygame.draw.rect(surface, (10, 15, 26), (bar_x, bar_y, bar_w, bar_h), border_radius=4)
            gw = max(0, int(bar_w * (u.display_hp / u.max_hp)))
            if gw > 0:
                pygame.draw.rect(surface, (254, 240, 138), (bar_x, bar_y, gw, bar_h), border_radius=4)
            hw_fill = max(0, int(bar_w * (max(0, u.hp) / u.max_hp)))
            if hw_fill > 0:
                bar_col = COLOR_GREEN if u.team == "player" else (COLOR_PURPLE if u.elite and u.role == "archer" else COLOR_RED)
                pygame.draw.rect(surface, bar_col, (bar_x, bar_y, hw_fill, bar_h), border_radius=4)
            hp_txt = self.key_font.render(f"{max(0, u.hp)}/{u.max_hp}", True, (255, 255, 255))
            surface.blit(hp_txt, hp_txt.get_rect(center=(bar_x + bar_w // 2, bar_y + bar_h // 2)))

            y_off += card_h + card_gap

        for btn in self.buttons:
            btn.draw(surface, self.font, self.key_font)

        log_box = pygame.Rect(hx, 474, hw, 172)
        pygame.draw.rect(surface, (14, 20, 34), log_box, border_radius=8)
        pygame.draw.rect(surface, (42, 56, 84), log_box, 1, border_radius=8)
        hdr = self.key_font.render("COMBAT LOG", True, COLOR_TEXT_MUTED)
        surface.blit(hdr, (log_box.x + 10, log_box.y + 8))
        for i, (msg, col) in enumerate(self.logs[-6:]):
            ls = self.small_font.render(msg[:38], True, col)
            surface.blit(ls, (log_box.x + 10, log_box.y + 28 + i * 22))

    def _draw_level_clear_overlay(self, surface):
        overlay = pygame.Surface((BOARD_PX, BOARD_PX), pygame.SRCALPHA)
        overlay.fill((8, 12, 22, 198))
        surface.blit(overlay, (BOARD_PAD, BOARD_PAD))

        cx = BOARD_PAD + BOARD_PX // 2
        cy = BOARD_PAD + BOARD_PX // 2
        t_surf = self.banner_font.render(f"LEVEL {self.level} CLEARED!", True, COLOR_GOLD)
        surface.blit(t_surf, t_surf.get_rect(center=(cx, cy - 72)))

        next_name = LEVELS[self.level + 1]["name"]
        sub = f"Next Stage: Level {self.level + 1} — {next_name}"
        s_surf = self.hdr_font.render(sub, True, COLOR_CYAN)
        surface.blit(s_surf, s_surf.get_rect(center=(cx, cy - 22)))

        reward = "Reward: +20 HP Rest Heal  •  +1 Heal Potion"
        r_surf = self.font.render(reward, True, COLOR_GREEN)
        surface.blit(r_surf, r_surf.get_rect(center=(cx, cy + 12)))

        self.btn_next_level.enabled = True
        self.btn_next_level.draw(surface, self.hdr_font, self.key_font)

    def _draw_game_over_overlay(self, surface):
        overlay = pygame.Surface((BOARD_PX, BOARD_PX), pygame.SRCALPHA)
        overlay.fill((8, 12, 22, 198))
        surface.blit(overlay, (BOARD_PAD, BOARD_PAD))

        cx = BOARD_PAD + BOARD_PX // 2
        cy = BOARD_PAD + BOARD_PX // 2
        is_win = self.winner == "player"
        title_str = "GRAND VICTORY!" if is_win else "DEFEAT"
        title_col = COLOR_GOLD if is_win else COLOR_RED
        t_surf = self.banner_font.render(title_str, True, title_col)
        surface.blit(t_surf, t_surf.get_rect(center=(cx, cy - 64)))

        sub = f"Total Turns: {self.stats['total_turns']}   •   DMG Dealt: {self.stats['dmg_dealt']}   •   Crits: {self.stats['crits']}"
        s_surf = self.font.render(sub, True, COLOR_TEXT)
        surface.blit(s_surf, s_surf.get_rect(center=(cx, cy - 12)))

        s2 = self.font.render(f"DMG Taken: {self.stats['dmg_taken']}   •   Reached Level {self.level}/{self.max_level}", True, COLOR_TEXT_MUTED)
        surface.blit(s2, s2.get_rect(center=(cx, cy + 16)))

        prompt = self.hdr_font.render("Press R to Play Again  •  TAB for Main Menu", True, COLOR_CYAN)
        surface.blit(prompt, prompt.get_rect(center=(cx, cy + 68)))

    def draw(self):
        if self.screen_mode == "MENU":
            self._draw_menu(self.screen)
            return
        if self.screen_mode == "HOW_TO_PLAY":
            self._draw_how_to_play(self.screen)
            return

        sx = int(random.uniform(-self.shake_power, self.shake_power)) if self.shake_power > 0.3 else 0
        sy = int(random.uniform(-self.shake_power, self.shake_power)) if self.shake_power > 0.3 else 0

        frame = self.screen
        frame.blit(self.board_surface, (sx, sy))

        mote_col = self.level_cfg["mote_color"]
        for m in self.ambient_motes:
            alpha = int(45 + 35 * math.sin(m[5]))
            r = max(1, int(m[4]))
            ms = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
            pygame.draw.circle(ms, (*mote_col, alpha), (r + 1, r + 1), r)
            frame.blit(ms, (int(m[0]), int(m[1])))

        self._draw_overlays(frame)
        self._draw_obstacles(frame)

        ordered = sorted(self.all_units, key=lambda u: u.vy)
        for u in ordered:
            u.draw_shadow(frame)
        for u in ordered:
            u.draw(frame)

        for r in self.rings:
            r.draw(frame)
        for pr in self.projectiles:
            pr.draw(frame)
        for sl in self.slashes:
            sl.draw(frame)
        for p in self.particles:
            p.draw(frame)
        for ft in self.floating_texts:
            ft.draw(frame, self.dmg_font)

        if self.turn_state == "LEVEL_CLEAR":
            self._draw_level_clear_overlay(frame)
        elif self.turn_state == "GAME_OVER":
            self._draw_game_over_overlay(frame)

        self._draw_hud(frame)
        pygame.display.flip()

    # --- MAIN EVENT LOOP ---
    def run(self):
        running = True
        while running:
            dt = min(self.clock.tick(FPS) / 1000.0, 0.05)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif self.screen_mode == "MENU":
                    if event.type == pygame.MOUSEMOTION:
                        mx, my = event.pos
                        for btn in self.menu_buttons:
                            btn.hovered = btn.rect.collidepoint(mx, my)
                    elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        mx, my = event.pos
                        if self.btn_menu_play.rect.collidepoint(mx, my):
                            self.start_game(1)
                        elif self.btn_menu_help.rect.collidepoint(mx, my):
                            self.sfx.play("select")
                            self.screen_mode = "HOW_TO_PLAY"
                        elif self.btn_menu_sfx.rect.collidepoint(mx, my):
                            self.sfx.muted = not self.sfx.muted
                        elif self.btn_menu_quit.rect.collidepoint(mx, my):
                            running = False
                    elif event.type == pygame.KEYDOWN:
                        if event.key in (pygame.K_ESCAPE, pygame.K_q):
                            running = False
                        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                            self.start_game(1)
                        elif event.key == pygame.K_i:
                            self.sfx.play("select")
                            self.screen_mode = "HOW_TO_PLAY"
                        elif event.key == pygame.K_m:
                            self.sfx.muted = not self.sfx.muted

                elif self.screen_mode == "HOW_TO_PLAY":
                    if event.type == pygame.MOUSEMOTION:
                        self.btn_help_back.hovered = self.btn_help_back.rect.collidepoint(*event.pos)
                    elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        if self.btn_help_back.rect.collidepoint(*event.pos):
                            self.sfx.play("select")
                            self.screen_mode = "MENU"
                    elif event.type == pygame.KEYDOWN:
                        if event.key in (pygame.K_ESCAPE, pygame.K_q):
                            running = False
                        elif event.key in (pygame.K_b, pygame.K_RETURN, pygame.K_SPACE, pygame.K_TAB, pygame.K_i):
                            self.sfx.play("select")
                            self.screen_mode = "MENU"

                elif event.type == pygame.MOUSEMOTION:
                    mx, my = event.pos
                    for btn in self.buttons:
                        btn.hovered = btn.rect.collidepoint(mx, my)
                    self.btn_next_level.hovered = (
                        self.turn_state == "LEVEL_CLEAR" and self.btn_next_level.rect.collidepoint(mx, my)
                    )
                    cell = screen_to_grid(mx, my)
                    if cell != self.hover_cell:
                        self.hover_cell = cell
                        if self.turn_state == "PLAYER_MOVE" and cell in self.valid_moves:
                            self.hover_path = self.find_path_astar((self.knight.x, self.knight.y), cell)
                        else:
                            self.hover_path = []

                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mx, my = event.pos
                    if self.turn_state == "LEVEL_CLEAR" and self.btn_next_level.rect.collidepoint(mx, my):
                        self.advance_to_next_level()
                        continue
                    if self.btn_restart.rect.collidepoint(mx, my):
                        self.reset_game()
                        continue
                    if self.btn_mute.rect.collidepoint(mx, my):
                        self.sfx.muted = not self.sfx.muted
                        continue
                    if self.btn_exit.rect.collidepoint(mx, my):
                        running = False
                        continue
                    if self.btn_attack.enabled and self.btn_attack.rect.collidepoint(mx, my):
                        self.player_attack()
                        continue
                    if self.btn_defend.enabled and self.btn_defend.rect.collidepoint(mx, my):
                        self.player_defend()
                        continue
                    if self.btn_heal.enabled and self.btn_heal.rect.collidepoint(mx, my):
                        self.player_heal()
                        continue
                    if self.btn_skip.enabled and self.btn_skip.rect.collidepoint(mx, my):
                        self.turn_state = "PLAYER_ACTION"
                        self.valid_moves = []
                        self.hover_path = []
                        self.add_log("Skipped move. Choose an action!", COLOR_TEXT_MUTED)
                        continue

                    cell = screen_to_grid(mx, my)
                    if cell is not None:
                        if self.turn_state == "PLAYER_MOVE" and cell in self.valid_moves:
                            self.sfx.play("select")
                            self.player_move_to(*cell)
                        elif self.turn_state == "PLAYER_ACTION":
                            clicked = self.get_unit_at(*cell)
                            if clicked and clicked.team == "ai":
                                self.player_attack(target=clicked)

                elif event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_ESCAPE, pygame.K_q):
                        running = False
                    elif event.key == pygame.K_TAB:
                        self.sfx.play("select")
                        self.screen_mode = "MENU"
                    elif event.key == pygame.K_r:
                        self.reset_game()
                    elif event.key == pygame.K_m:
                        self.sfx.muted = not self.sfx.muted
                    elif self.turn_state == "LEVEL_CLEAR" and event.key in (pygame.K_n, pygame.K_RETURN):
                        self.advance_to_next_level()
                    elif event.key == pygame.K_SPACE and self.turn_state == "PLAYER_MOVE":
                        self.turn_state = "PLAYER_ACTION"
                        self.valid_moves = []
                        self.hover_path = []
                        self.add_log("Skipped move. Choose an action!", COLOR_TEXT_MUTED)
                    elif self.turn_state == "PLAYER_ACTION":
                        if event.key == pygame.K_a:
                            self.player_attack()
                        elif event.key == pygame.K_d:
                            self.player_defend()
                        elif event.key == pygame.K_h:
                            self.player_heal()

            self.update(dt)
            self.draw()

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    TacticalGame().run()