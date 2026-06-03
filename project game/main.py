import pygame
import sys
import math
import time
import random
import os

# --- Colors ---
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (40, 40, 40)
DARK_GRAY = (18, 24, 40)
LIGHT_GRAY = (200, 200, 200)
RED = (220, 50, 50)
BLUE = (50, 120, 220)
YELLOW = (240, 220, 80)
GREEN = (90, 200, 90)
ORANGE = (245, 160, 40)
PURPLE = (180, 90, 200)
PANEL_BG = (15, 15, 35)

SCREEN_WIDTH = 900
SCREEN_HEIGHT = 650
FPS = 60

# Layout constants for organized positioning (in pixels)
HUD_LEFT = 40
HUD_TOP = 15
HUD_WIDTH = SCREEN_WIDTH - 80
HUD_HEIGHT = 90
ARENA_TOP = 110
ARENA_LEFT = 50
ARENA_WIDTH = SCREEN_WIDTH - 100
ARENA_HEIGHT = 430
MESSAGE_Y = 600

# Level-based time limits (in seconds)
LEVEL_TIME_LIMITS = {
    1: 90,
    2: 75,
    3: 60,
}

COLOR_MAP = {
    'Merah': RED,
    'Biru': BLUE,
    'Kuning': YELLOW,
    'Hijau': GREEN,
}

# Assets folder for sounds
SOUND_FOLDER = os.path.join(os.path.dirname(__file__), 'assets', 'sounds')
DEBUG_AUDIO = False


def find_sound_file(name):
    """Find a sound file in assets/sounds by basename, ignoring extension and case."""
    if not os.path.isdir(SOUND_FOLDER):
        return None
    target = name.lower()
    for filename in os.listdir(SOUND_FOLDER):
        base, ext = os.path.splitext(filename)
        if ext.lower() in ('.wav', '.mp3', '.ogg') and base.lower() == target:
            return os.path.join(SOUND_FOLDER, filename)
    return None


def load_sound_safe(name):
    """Load a sound effect safely.
    Supports .wav, .mp3, and .ogg, and ignores capitalization.
    Returns a pygame.mixer.Sound object or None when unavailable.
    """
    if not pygame.mixer.get_init():
        return None
    path = find_sound_file(name)
    if path is None:
        if DEBUG_AUDIO:
            print(f'[AUDIO] missing sound file for key: {name}')
        return None
    try:
        sound = pygame.mixer.Sound(path)
        if DEBUG_AUDIO:
            print(f'[AUDIO] loaded sound: {os.path.basename(path)}')
        return sound
    except Exception as e:
        if DEBUG_AUDIO:
            print(f'[AUDIO] failed to load sound {path}: {e}')
        return None


class Player:
    def __init__(self, x, y, speed=4):
        self.x = x
        self.y = y
        self.radius = 20
        self.speed = speed
        self.color = WHITE
        self.holding = None  # Ring

    def move(self, dx, dy, arena_rect):
        new_x = self.x + dx * self.speed
        new_y = self.y + dy * self.speed
        if arena_rect.left + self.radius <= new_x <= arena_rect.right - self.radius:
            self.x = new_x
        if arena_rect.top + self.radius <= new_y <= arena_rect.bottom - self.radius:
            self.y = new_y

    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius * 2, self.radius * 2)

    def draw(self, surface):
        # simple robot drawing
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y - 10)), 14)
        pygame.draw.rect(surface, (200,200,210), (self.x - 14, self.y - 2, 28, 26), border_radius=6)
        pygame.draw.circle(surface, BLACK, (int(self.x - 6), int(self.y - 14)), 3)
        pygame.draw.circle(surface, BLACK, (int(self.x + 6), int(self.y - 14)), 3)
        if self.holding:
            pygame.draw.circle(surface, COLOR_MAP[self.holding.color_name], (int(self.x), int(self.y + 30)), 10, 6)


class Ring:
    def __init__(self, x, y, color_name):
        self.start_x = x
        self.start_y = y
        self.x = x
        self.y = y
        self.radius = 16
        self.color_name = color_name
        self.color = COLOR_MAP[color_name]
        self.is_carried = False
        self.is_completed = False

    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius * 2, self.radius * 2)

    def draw(self, surface):
        if self.is_carried or self.is_completed:
            return
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius, 6)
        pygame.draw.circle(surface, DARK_GRAY, (int(self.x), int(self.y)), self.radius - 4, 3)


class DropZone:
    def __init__(self, x, y, width, height, color_name):
        self.rect = pygame.Rect(x, y, width, height)
        self.color_name = color_name
        self.color = COLOR_MAP[color_name]

    def draw(self, surface):
        zone_surface = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        zone_surface.fill((*self.color, 40))
        surface.blit(zone_surface, self.rect.topleft)
        pygame.draw.rect(surface, self.color, self.rect, 3, border_radius=10)
        draw_text(surface, self.color_name, self.rect.centerx, self.rect.centery, 18, self.color, center=True)


class PatrolBot:
    """
    PatrolBot: obstacle that moves between two waypoints.
    Uses a simple waypoint/patrol movement algorithm:
    - Move towards current target waypoint with constant speed.
    - When within small threshold, swap the target (back-and-forth patrol).
    This is a deterministic, low-cost movement suitable as an obstacle.
    """
    def __init__(self, x1, y1, x2, y2, speed=1.5):
        self.start = (x1, y1)
        self.end = (x2, y2)
        self.x = x1
        self.y = y1
        self.speed = speed
        self.target = self.end
        self.radius = 14
        self.color = PURPLE
        self.last_hit_time = 0

    def update(self, dt):
        tx, ty = self.target
        dx = tx - self.x
        dy = ty - self.y
        dist = math.hypot(dx, dy)
        if dist < 2:
            # swap target
            self.target = self.start if self.target == self.end else self.end
            return
        nx = dx / dist
        ny = dy / dist
        self.x += nx * self.speed * dt
        self.y += ny * self.speed * dt

    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surface, BLACK, (int(self.x), int(self.y)), self.radius, 2)

    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius * 2, self.radius * 2)


class ChargingStation:
    def __init__(self, x, y, size=40):
        self.rect = pygame.Rect(x - size//2, y - size//2, size, size)
        self.color = (120, 200, 200)

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, self.rect, border_radius=6)
        draw_text(surface, 'CHG', self.rect.centerx, self.rect.centery, 16, BLACK, center=True)


class Game:
    MENU = 'MENU'
    HOW = 'HOW_TO_PLAY'
    PLAYING = 'PLAYING'
    WIN = 'WIN'
    GAME_OVER = 'GAME_OVER'

    def __init__(self):
        pygame.init()
        self.audio_available = False
        try:
            pygame.mixer.init()
            self.audio_available = True
        except Exception:
            self.audio_available = False

        pygame.display.set_caption('Robot Ring Sorter: Color Mission')
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont('arial', 22)
        self.large_font = pygame.font.SysFont('arial', 34)

        self.bgm_path = find_sound_file('gamebacksound')
        self.bgm_volume = 0.35
        self.sfx_volume = 0.75
        self.current_bgm = None

        # Load sound effects safely
        self.sounds = {
            'pickup': load_sound_safe('pickup'),
            'correct': load_sound_safe('correct'),
            'wrong': load_sound_safe('Wrong'),
            'hit': load_sound_safe('hit'),
            'win': load_sound_safe('win'),
            'game_over': load_sound_safe('gameover'),
            'click': load_sound_safe('click'),
        }

        for sound in self.sounds.values():
            if sound:
                sound.set_volume(self.sfx_volume)

        # Game state and configuration
        self.level = 1
        self.reset_game()
        self.state = self.MENU

    def reset_game(self, keep_level=True):
        if not keep_level:
            self.level = 1
        self.player = Player(100, ARENA_TOP + 50)
        self.arena_rect = pygame.Rect(ARENA_LEFT, ARENA_TOP, ARENA_WIDTH, ARENA_HEIGHT)
        dropzone_y = self.arena_rect.bottom - 90
        dz_width = 130
        dz_height = 65
        dz_spacing = (ARENA_WIDTH - 4 * dz_width) // 5
        self.dropzones = [
            DropZone(ARENA_LEFT + dz_spacing, dropzone_y, dz_width, dz_height, 'Merah'),
            DropZone(ARENA_LEFT + dz_spacing * 2 + dz_width, dropzone_y, dz_width, dz_height, 'Biru'),
            DropZone(ARENA_LEFT + dz_spacing * 3 + dz_width * 2, dropzone_y, dz_width, dz_height, 'Kuning'),
            DropZone(ARENA_LEFT + dz_spacing * 4 + dz_width * 3, dropzone_y, dz_width, dz_height, 'Hijau'),
        ]

        # Level-based time limit
        self.time_limit = LEVEL_TIME_LIMITS.get(self.level, 60)

        # Rings randomized per game
        self.rings = []
        ring_colors = ['Merah', 'Biru', 'Kuning', 'Hijau', 'Merah', 'Biru']
        used_positions = []
        for color in ring_colors:
            x, y = self.get_random_ring_position(used_positions)
            self.rings.append(Ring(x, y, color))
            used_positions.append((x, y))

        # PatrolBots based on level
        self.patrols = []
        if self.level >= 2:
            # create one patrol bot
            p_speed = 0.8 + 0.8 * (self.level - 1)
            self.patrols.append(PatrolBot(self.arena_rect.left + 120, self.arena_rect.top + 80,
                                          self.arena_rect.right - 120, self.arena_rect.top + 80, speed=p_speed))
        if self.level >= 3:
            # add second faster patrol for level 3
            self.patrols.append(PatrolBot(self.arena_rect.left + 160, self.arena_rect.centery,
                                          self.arena_rect.right - 160, self.arena_rect.centery, speed=p_speed + 0.6))

        # Charging station
        ch_x = self.arena_rect.right - 60
        ch_y = self.arena_rect.top + 60
        self.charging = ChargingStation(ch_x, ch_y)

        # Stats
        self.score = 0
        self.correct_count = 0
        self.wrong_count = 0
        self.completed_count = 0
        self.patrol_hits = 0
        self.bonus_time = 0
        self.final_score = 0

        # Battery follows remaining time: when time reaches 0, battery reaches 0 too.
        self.battery = 100.0
        self.battery_recharge_per_sec = 25.0 / (self.time_limit / 60.0)  # scaled recharge rate by level duration

        # Timer using accumulator pattern
        self.play_accum = 0.0
        self.play_start_time = None
        self.elapsed = 0.0

        # feedback
        self.recommend_ring = None
        self.target_zone = None
        self.path_message = ''
        self.feedback_message = ''
        self.feedback_timer = 0
        self.feedback_color = WHITE

        # patrol hit cooldown seconds to avoid repeated penalties
        self.patrol_hit_cooldown = 1.5

    def get_random_ring_position(self, used_positions):
        min_x = self.arena_rect.left + 40
        max_x = self.arena_rect.right - 40
        min_y = self.arena_rect.top + 40
        max_y = self.arena_rect.bottom - 140

        while True:
            x = random.randint(min_x, max_x)
            y = random.randint(min_y, max_y)
            ring_rect = pygame.Rect(x - 20, y - 20, 40, 40)
            if ring_rect.colliderect(self.player.get_rect()):
                continue
            overlap = False
            for px, py in used_positions:
                if math.hypot(px - x, py - y) < 80:
                    overlap = True
                    break
            if overlap:
                continue
            for zone in self.dropzones:
                if ring_rect.colliderect(zone.rect.inflate(20, 20)):
                    overlap = True
                    break
            if overlap:
                continue
            return x, y

    def run(self):
        while True:
            dt = self.clock.get_time() / 16.0  # normalized dt for movement smoothing
            self.handle_events()
            self.update(dt)
            self.draw()
            pygame.display.flip()
            self.clock.tick(FPS)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if self.state == self.MENU:
                self.handle_menu_events(event)
            elif self.state == self.HOW:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.state = self.MENU
            elif self.state == self.PLAYING:
                self.handle_playing_events(event)
            elif self.state in (self.WIN, self.GAME_OVER):
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        # restart at level 1 after keyboard restart
                        self.level = 1
                        self.reset_game()
                        self.state = self.PLAYING
                        self.start_timer()
                    elif event.key == pygame.K_ESCAPE:
                        self.state = self.MENU

    def handle_menu_events(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            if self.button_start.collidepoint(mx, my):
                self.play_click()
                self.level = 1
                self.reset_game()
                self.state = self.PLAYING
                self.start_timer()
            elif self.button_how.collidepoint(mx, my):
                self.play_click()
                self.state = self.HOW
            elif self.button_exit.collidepoint(mx, my):
                pygame.quit()
                sys.exit()

    def handle_playing_events(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                self.try_pick_or_drop()
            elif event.key == pygame.K_ESCAPE:
                self.pause_timer()
                self.state = self.MENU

    def update(self, dt):
        # dt scaled: we use dt to scale patrol movement speed
        if self.state != self.PLAYING:
            self.elapsed = self.play_accum
            return

        # movement input
        keys = pygame.key.get_pressed()
        dx = dy = 0
        moving = False
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            dx = -1
            moving = True
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            dx = 1
            moving = True
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            dy = -1
            moving = True
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            dy = 1
            moving = True

        self.player.move(dx, dy, self.arena_rect)

        # update patrol bots
        for p in self.patrols:
            p.update(dt)
            if check_collision(self.player.get_rect(), p.get_rect()):
                now = time.time()
                if now - p.last_hit_time > self.patrol_hit_cooldown:
                    p.last_hit_time = now
                    self.handle_patrol_hit(p)

        # compute elapsed
        if self.play_start_time is None:
            self.elapsed = self.play_accum
        else:
            self.elapsed = self.play_accum + (time.time() - self.play_start_time)

        # charging: add time based on charged battery percentage
        if self.player.get_rect().colliderect(self.charging.rect):
            charge_percent = self.battery_recharge_per_sec * (self.clock.get_time() / 1000.0)
            charged_seconds = self.time_limit * (charge_percent / 100.0)
            self.add_time(charged_seconds)
            if self.play_start_time is None:
                self.elapsed = self.play_accum
            else:
                self.elapsed = self.play_accum + (time.time() - self.play_start_time)

        self.sync_battery_with_time()
        self.update_target_guidance()
        self.update_feedback_timer()

        # check battery end
        if self.battery <= 0:
            self.end_game(False)
            self.play_sound('game_over')
            return

        # check time or completion
        if self.elapsed >= self.time_limit:
            self.end_game(False)
            self.play_sound('game_over')
        elif self.check_all_rings_sorted():
            # level up or win
            if self.level < 3:
                self.level += 1
                self.feedback(f'Level {self.level}!', GREEN)
                self.reset_game(keep_level=True)
                self.start_timer()
            else:
                self.end_game(True)
                self.play_sound('win')

    def handle_patrol_hit(self, patrol):
        # penalty on collision with patrol bot
        self.score -= 25
        self.patrol_hits += 1
        self.feedback('-25 Tertabrak patrol bot!', RED)
        self.play_sound('hit')
        # move player slightly back to a safe position
        self.player.x = max(self.arena_rect.left + self.player.radius, self.player.x - 40)
        self.player.y = max(self.arena_rect.top + self.player.radius, self.player.y - 40)

    def update_target_guidance(self):
        if self.player.holding is None:
            self.recommend_ring = greedy_find_nearest_ring(self.rings, (self.player.x, self.player.y))
            if self.recommend_ring:
                self.target_zone = None
                self.path_message = f'Rekomendasi: Ambil ring {self.recommend_ring.color_name}'
            else:
                self.path_message = 'Semua ring sudah selesai'
        else:
            self.recommend_ring = None
            self.target_zone = self.get_target_dropzone(self.player.holding.color_name)
            if self.target_zone:
                self.path_message = f'Rekomendasi: Antar ring {self.player.holding.color_name} ke dropzone'
            else:
                self.path_message = 'Ring tidak memiliki target dropzone'

    def update_feedback_timer(self):
        if self.feedback_timer > 0:
            self.feedback_timer -= 1
        else:
            self.feedback_message = ''

    def start_timer(self):
        self.play_accum = 0.0
        self.play_start_time = time.time()

    def pause_timer(self):
        if self.play_start_time is not None:
            self.play_accum += time.time() - self.play_start_time
            self.play_start_time = None

    def add_time(self, seconds):
        if self.play_start_time is not None:
            current_elapsed = self.play_accum + (time.time() - self.play_start_time)
            self.play_accum = max(0.0, current_elapsed - seconds)
            self.play_start_time = time.time()
        else:
            self.play_accum = max(0.0, self.play_accum - seconds)

    def sync_battery_with_time(self):
        remaining_time = max(0.0, self.time_limit - self.elapsed)
        self.battery = min(100.0, (remaining_time / self.time_limit) * 100.0)

    def end_game(self, win):
        self.pause_timer()
        self.elapsed = self.play_accum
        self.bonus_time = int(max(0, self.time_limit - self.elapsed) * 2) if win else 0
        self.final_score = self.score + self.bonus_time
        self.stop_bgm()
        self.state = self.WIN if win else self.GAME_OVER

    def try_pick_or_drop(self):
        if self.player.holding is None:
            for ring in self.rings:
                if not ring.is_carried and not ring.is_completed and check_collision(self.player.get_rect(), ring.get_rect()):
                    ring.is_carried = True
                    self.player.holding = ring
                    self.feedback('Ring diangkat: ' + ring.color_name, YELLOW)
                    self.play_sound('pickup')
                    break
        else:
            for zone in self.dropzones:
                if check_collision(self.player.get_rect(), zone.rect):
                    if check_color_match(self.player.holding.color_name, zone.color_name):
                        self.player.holding.is_carried = False
                        self.player.holding.is_completed = True
                        self.player.holding = None
                        self.correct_count += 1
                        self.completed_count += 1
                        self.calculate_score('correct')
                        self.feedback('+100 Benar!', GREEN)
                        self.play_sound('correct')
                    else:
                        self.wrong_count += 1
                        self.calculate_score('wrong')
                        self.feedback('-50 Salah warna!', RED)
                        self.play_sound('wrong')
                    break

    def check_all_rings_sorted(self):
        return all(ring.is_completed for ring in self.rings)

    def get_target_dropzone(self, color_name):
        for zone in self.dropzones:
            if zone.color_name == color_name:
                return zone
        return None

    def calculate_score(self, result_type):
        if result_type == 'correct':
            self.score += 100
        elif result_type == 'wrong':
            self.score -= 50
        self.final_score = self.score

    def feedback(self, message, color):
        self.feedback_message = message
        self.feedback_color = color
        self.feedback_timer = int(FPS * 1.2)

    def play_sound(self, key):
        # Play a sound effect if it was successfully loaded.
        s = self.sounds.get(key)
        if s:
            try:
                s.play()
            except Exception:
                pass

    def play_click(self):
        self.play_sound('click')

    def play_bgm(self, key):
        # Play background music once and loop it, avoid restarting every frame.
        if not self.audio_available or key != 'bgm' or self.bgm_path is None:
            return
        if self.current_bgm == key and pygame.mixer.music.get_busy():
            return
        try:
            pygame.mixer.music.stop()
            pygame.mixer.music.load(self.bgm_path)
            pygame.mixer.music.set_volume(self.bgm_volume)
            pygame.mixer.music.play(-1)
            self.current_bgm = key
        except Exception:
            pass

    def stop_bgm(self):
        # Stop the background music cleanly.
        if not self.audio_available:
            self.current_bgm = None
            return
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass
        self.current_bgm = None

    def update_bgm_state(self):
        if self.state in (self.MENU, self.HOW, self.PLAYING):
            self.play_bgm('bgm')
        else:
            self.stop_bgm()

    def draw(self):
        self.update_bgm_state()
        self.screen.fill((35, 35, 45))
        if self.state == self.MENU:
            self.draw_menu()
        elif self.state == self.HOW:
            self.draw_how_to_play()
        elif self.state in (self.PLAYING, self.WIN, self.GAME_OVER):
            self.draw_gameplay()
            if self.state == self.WIN:
                self.draw_end_screen('YOU WIN!', 'Tekan R untuk main lagi atau ESC untuk kembali ke menu', won=True)
            elif self.state == self.GAME_OVER:
                self.draw_end_screen('GAME OVER', 'Tekan R untuk coba lagi atau ESC untuk kembali ke menu', won=False)

    def draw_menu(self):
        self.screen.fill((15, 15, 30))

        center_x = SCREEN_WIDTH // 2
        title_y = 118
        button_width = 300
        button_height = 58
        button_gap = 24
        button_start_y = 245

        title = self.large_font.render('Robot Ring Sorter: Color Mission', True, WHITE)
        self.screen.blit(title, title.get_rect(center=(center_x, title_y)))
        draw_text(self.screen, 'Sortir semua ring ke warna yang tepat', center_x, title_y + 52, 18, LIGHT_GRAY, center=True)

        self.button_start = pygame.Rect(center_x - button_width // 2, button_start_y, button_width, button_height)
        self.button_how = pygame.Rect(center_x - button_width // 2, self.button_start.bottom + button_gap, button_width, button_height)
        self.button_exit = pygame.Rect(center_x - button_width // 2, self.button_how.bottom + button_gap, button_width, button_height)
        for rect, text in [
            (self.button_start, 'Start Game'),
            (self.button_how, 'How to Play'),
            (self.button_exit, 'Exit')
        ]:
            pygame.draw.rect(self.screen, LIGHT_GRAY, rect, border_radius=12)
            draw_text(self.screen, text, rect.centerx, rect.centery, 26, BLACK, center=True)

        draw_text(self.screen, 'Klik tombol untuk memulai.', center_x, self.button_exit.bottom + 42, 20, WHITE, center=True)

    def draw_how_to_play(self):
        self.screen.fill((10, 20, 50))
        draw_text(self.screen, 'How to Play', SCREEN_WIDTH // 2, 42, 34, YELLOW, center=True)

        left_steps = [
            '1. Tekan tombol Start Game untuk memulai permainan.',
            '2. Gerakkan robot menggunakan tombol W, A, S, D atau tombol panah.',
            '3. Dekati ring berwarna yang ada di dalam arena.',
            '4. Tekan SPACE untuk mengambil ring saat robot menyentuh ring.',
            '5. Setelah membawa ring, arahkan robot ke kotak warna yang sesuai.',
            '6. Tekan SPACE lagi untuk meletakkan ring.',
            '7. Jika warna ring sesuai dengan kotaknya, skor bertambah 100.',
        ]
        right_steps = [
            '8. Jika warna ring salah, skor berkurang 50.',
            '9. Hindari PatrolBot karena tabrakan akan mengurangi skor.',
            '10. Perhatikan baterai robot. Baterai berkurang saat robot bergerak.',
            '11. Untuk mengisi baterai, arahkan robot ke kotak CHG.',
            '12. Selesaikan semua ring sebelum waktu habis.',
            '13. Jika semua ring selesai, kamu akan lanjut ke level berikutnya.',
            '14. Selesaikan level terakhir untuk menang.',
        ]

        left_x = 45
        right_x = 475
        y_start = 95
        column_width = 380
        y = y_start
        for line in left_steps:
            y += self.draw_wrapped_text(self.screen, line, left_x, y, 14, WHITE, column_width, 19) + 8

        y = y_start
        for line in right_steps:
            y += self.draw_wrapped_text(self.screen, line, right_x, y, 14, WHITE, column_width, 19) + 8

        controls_y = 405
        draw_text(self.screen, 'Kontrol', SCREEN_WIDTH // 2, controls_y, 22, YELLOW, center=True)
        controls = [
            'WASD / Arrow Keys: Bergerak',
            'SPACE: Ambil atau letakkan ring',
            'ESC: Kembali ke menu',
            'R: Main ulang setelah game selesai',
        ]
        for index, line in enumerate(controls):
            draw_text(self.screen, line, SCREEN_WIDTH // 2, controls_y + 42 + index * 30, 18, LIGHT_GRAY, center=True)

        draw_text(self.screen, 'Tekan ESC untuk kembali ke menu', SCREEN_WIDTH // 2, SCREEN_HEIGHT - 38, 18, LIGHT_GRAY, center=True)

    def draw_wrapped_text(self, surface, text, x, y, size, color, max_width, line_height):
        font = pygame.font.SysFont('arial', size, bold=True)
        words = text.split()
        lines = []
        current = ''
        for word in words:
            candidate = word if not current else f'{current} {word}'
            if font.size(candidate)[0] <= max_width:
                current = candidate
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)

        for index, line in enumerate(lines):
            text_surface = font.render(line, True, color)
            surface.blit(text_surface, (x, y + index * line_height))
        return len(lines) * line_height

    def draw_gameplay(self):
        self.draw_arena_background()
        pygame.draw.rect(self.screen, WHITE, self.arena_rect, 4, border_radius=12)

        # draw dropzones
        for zone in self.dropzones:
            zone.draw(self.screen)

        # draw charging station
        self.charging.draw(self.screen)

        # draw rings
        for ring in self.rings:
            ring.draw(self.screen)

        # draw patrol bots
        for p in self.patrols:
            p.draw(self.screen)

        # guidance
        if self.player.holding and self.target_zone:
            self.draw_guidance_line((self.player.x, self.player.y), self.target_zone.rect.center, self.player.holding.color)
        elif self.recommend_ring:
            self.draw_guidance_line((self.player.x, self.player.y), (self.recommend_ring.x, self.recommend_ring.y), ORANGE)
            pygame.draw.circle(self.screen, ORANGE, (int(self.recommend_ring.x), int(self.recommend_ring.y)), self.recommend_ring.radius + 6, 2)

        self.player.draw(self.screen)
        self.draw_hud()
        self.draw_feedback()

    def draw_arena_background(self):
        self.screen.fill(DARK_GRAY)
        pygame.draw.rect(self.screen, DARK_GRAY, self.arena_rect)
        for x in range(self.arena_rect.left + 20, self.arena_rect.right, 40):
            pygame.draw.line(self.screen, (50, 50, 80), (x, self.arena_rect.top), (x, self.arena_rect.bottom), 1)
        for y in range(self.arena_rect.top + 20, self.arena_rect.bottom, 40):
            pygame.draw.line(self.screen, (50, 50, 80), (self.arena_rect.left, y), (self.arena_rect.right, y), 1)

    def draw_hud(self):
        score_text = f'Skor: {self.score}'
        time_text = f'Waktu: {max(0, int(self.time_limit - self.elapsed))}s'
        level_text = f'Level: {self.level}'
        carry_text = f'Membawa: {self.player.holding.color_name if self.player.holding else "Tidak ada"}'
        completed_text = f'Selesai: {self.completed_count}/{len(self.rings)}'

        hud_rect = pygame.Rect(HUD_LEFT, HUD_TOP, HUD_WIDTH, HUD_HEIGHT)
        pygame.draw.rect(self.screen, PANEL_BG, hud_rect, border_radius=12)
        pygame.draw.rect(self.screen, LIGHT_GRAY, hud_rect, 2, border_radius=12)

        draw_text(self.screen, score_text, 60, 30, 18, WHITE)
        draw_text(self.screen, level_text, 220, 30, 18, WHITE)
        draw_text(self.screen, time_text, 390, 30, 18, WHITE)
        draw_text(self.screen, completed_text, 590, 30, 18, WHITE)

        draw_text(self.screen, carry_text, 60, 65, 16, LIGHT_GRAY)
        self.draw_battery_bar(self.screen, 420, 65, 260, 18, self.battery)

        draw_text(self.screen, self.path_message, SCREEN_WIDTH // 2, MESSAGE_Y, 18, ORANGE, center=True)

    def draw_battery_bar(self, surface, x, y, width, height, battery):
        label_font_size = 16
        percent_font_size = 16
        label_x = x
        bar_x = x + 90
        bar_y = y - 3
        battery_ratio = min(1.0, max(0.0, battery / 100.0))
        fill_width = int(width * battery_ratio)
        bar_color = GREEN if battery > 30 else ORANGE if battery > 10 else RED

        draw_text(surface, 'Baterai', label_x, y, label_font_size, LIGHT_GRAY)
        pygame.draw.rect(surface, GRAY, (bar_x, bar_y, width, height), border_radius=8)
        if fill_width > 0:
            pygame.draw.rect(surface, bar_color, (bar_x, bar_y, fill_width, height), border_radius=8)
        pygame.draw.rect(surface, LIGHT_GRAY, (bar_x, bar_y, width, height), 2, border_radius=8)
        draw_text(surface, f'{int(battery)}%', bar_x + width // 2, bar_y + height // 2, percent_font_size, WHITE, center=True)

    def draw_feedback(self):
        if self.feedback_message:
            draw_text(self.screen, self.feedback_message, SCREEN_WIDTH // 2, ARENA_TOP + ARENA_HEIGHT // 2 - 40, 28, self.feedback_color, center=True)

    def draw_guidance_line(self, start_pos, end_pos, color):
        pygame.draw.line(self.screen, color, start_pos, end_pos, 3)
        pygame.draw.circle(self.screen, color, (int(start_pos[0]), int(start_pos[1])), 6)
        pygame.draw.circle(self.screen, color, (int(end_pos[0]), int(end_pos[1])), 6)

    def draw_end_screen(self, title, hint, won):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 190))
        self.screen.blit(overlay, (0, 0))

        draw_text(self.screen, title, SCREEN_WIDTH // 2, 100, 52, YELLOW, center=True)
        draw_text(self.screen, f'Skor akhir: {self.final_score}', SCREEN_WIDTH // 2, 170, 28, WHITE, center=True)
        draw_text(self.screen, f'Level terakhir: {self.level}', SCREEN_WIDTH // 2, 210, 24, WHITE, center=True)
        draw_text(self.screen, f'Ring benar: {self.correct_count}', SCREEN_WIDTH // 2, 250, 24, GREEN, center=True)
        draw_text(self.screen, f'Ring salah: {self.wrong_count}', SCREEN_WIDTH // 2, 290, 24, RED, center=True)
        draw_text(self.screen, f'Tabrakan PatrolBot: {self.patrol_hits}', SCREEN_WIDTH // 2, 330, 24, ORANGE, center=True)
        draw_text(self.screen, f'Bonus waktu: {self.bonus_time}', SCREEN_WIDTH // 2, 370, 24, LIGHT_GRAY, center=True)
        draw_text(self.screen, f'Baterai tersisa: {int(self.battery)}%', SCREEN_WIDTH // 2, 410, 24, WHITE, center=True)
        draw_text(self.screen, hint, SCREEN_WIDTH // 2, 470, 22, WHITE, center=True)


# --- Algorithms and helpers ---

def greedy_find_nearest_ring(rings, player_pos):
    """Greedy algorithm: select the nearest active ring by Euclidean distance."""
    nearest = None
    best_distance = float('inf')
    for ring in rings:
        if ring.is_carried or ring.is_completed:
            continue
        distance = math.hypot(ring.x - player_pos[0], ring.y - player_pos[1])
        if distance < best_distance:
            best_distance = distance
            nearest = ring
    return nearest


def check_collision(rect_a, rect_b):
    return rect_a.colliderect(rect_b)


def check_color_match(ring_color, zone_color):
    return ring_color == zone_color


def draw_text(surface, text, x, y, size, color, center=False):
    font = pygame.font.SysFont('arial', size, bold=True)
    text_surface = font.render(str(text), True, color)
    text_rect = text_surface.get_rect()
    if center:
        text_rect.center = (x, y)
    else:
        text_rect.topleft = (x, y)
    surface.blit(text_surface, text_rect)


if __name__ == '__main__':
    Game().run()