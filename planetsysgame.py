import pygame
import math
import sys

pygame.init()

WIDTH, HEIGHT = 900, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Solar System Simulator")

clock = pygame.time.Clock()
font_large  = pygame.font.SysFont("Arial", 18, bold=True)
font_small  = pygame.font.SysFont("Arial", 13)
font_tiny   = pygame.font.SysFont("Arial", 11)
font_title  = pygame.font.SysFont("Arial", 52, bold=True)
font_sub    = pygame.font.SysFont("Arial", 16)

BLACK      = (5, 5, 15)
WHITE      = (255, 255, 255)
YELLOW     = (255, 220, 50)
DARK_GRAY  = (30, 30, 45)
PANEL_BG   = (15, 15, 30)
MUTED      = (140, 140, 160)
HIGHLIGHT  = (80, 160, 255)

PLANETS = [
    {
        "name": "Mercury",
        "color": (169, 169, 169),
        "radius": 4,
        "orbit_radius": 70,
        "speed": 4.74,
        "angle": 0.0,
        "info": [
            "Diameter: 4,879 km",
            "Day: 59 Earth days",
            "Year: 88 Earth days",
            "Temp: -180 to 430 °C",
            "Moons: 0",
            "Closest planet to the Sun.",
            "No atmosphere to hold heat.",
        ],
    },
    {
        "name": "Venus",
        "color": (230, 185, 90),
        "radius": 7,
        "orbit_radius": 110,
        "speed": 3.50,
        "angle": 1.0,
        "info": [
            "Diameter: 12,104 km",
            "Day: 243 Earth days",
            "Year: 225 Earth days",
            "Temp: ~465 °C (surface)",
            "Moons: 0",
            "Hottest planet in the system.",
            "Spins backwards vs most planets.",
        ],
    },
    {
        "name": "Earth",
        "color": (70, 130, 200),
        "radius": 8,
        "orbit_radius": 155,
        "speed": 2.98,
        "angle": 2.5,
        "info": [
            "Diameter: 12,742 km",
            "Day: 24 hours",
            "Year: 365.25 days",
            "Temp: avg 15 °C",
            "Moons: 1 (the Moon)",
            "Only known planet with life.",
            "71% surface covered in water.",
        ],
    },
    {
        "name": "Mars",
        "color": (188, 74, 40),
        "radius": 5,
        "orbit_radius": 205,
        "speed": 2.41,
        "angle": 4.0,
        "info": [
            "Diameter: 6,779 km",
            "Day: 24h 37m",
            "Year: 687 Earth days",
            "Temp: -125 to 20 °C",
            "Moons: 2 (Phobos, Deimos)",
            "Home to Olympus Mons,",
            "the tallest volcano known.",
        ],
    },
    {
        "name": "Jupiter",
        "color": (210, 160, 100),
        "radius": 22,
        "orbit_radius": 290,
        "speed": 1.31,
        "angle": 0.8,
        "info": [
            "Diameter: 139,820 km",
            "Day: ~10 hours",
            "Year: 12 Earth years",
            "Temp: -108 °C (cloud top)",
            "Moons: 95 known",
            "Largest planet in the system.",
            "The Great Red Spot is a storm",
            "older than 350 years.",
        ],
    },
    {
        "name": "Saturn",
        "color": (210, 190, 130),
        "radius": 18,
        "orbit_radius": 375,
        "speed": 0.97,
        "angle": 3.2,
        "has_rings": True,
        "info": [
            "Diameter: 116,460 km",
            "Day: ~10.7 hours",
            "Year: 29 Earth years",
            "Temp: -139 °C (cloud top)",
            "Moons: 146 known",
            "Its rings are made of ice",
            "and rock, up to 1 km thick.",
        ],
    },
    {
        "name": "Uranus",
        "color": (130, 210, 220),
        "radius": 12,
        "orbit_radius": 455,
        "speed": 0.68,
        "angle": 1.8,
        "info": [
            "Diameter: 50,724 km",
            "Day: ~17 hours",
            "Year: 84 Earth years",
            "Temp: -197 °C (cloud top)",
            "Moons: 28 known",
            "Rotates on its side (98° tilt).",
            "An ice giant, not a gas giant.",
        ],
    },
    {
        "name": "Neptune",
        "color": (60, 80, 200),
        "radius": 11,
        "orbit_radius": 520,
        "speed": 0.54,
        "angle": 5.0,
        "info": [
            "Diameter: 49,244 km",
            "Day: ~16 hours",
            "Year: 165 Earth years",
            "Temp: -201 °C (cloud top)",
            "Moons: 16 known",
            "Fastest winds in the system:",
            "up to 2,100 km/h.",
        ],
    },
]

SUN_POS = (WIDTH // 2, HEIGHT // 2 + 20)

speed_multiplier = 1.0
selected_planet = None
paused = False
show_labels = True


def draw_stars(surface, stars):
    for x, y, brightness in stars:
        c = int(brightness)
        pygame.draw.circle(surface, (c, c, c), (x, y), 1)


def generate_stars(n=200):
    import random
    return [(random.randint(0, WIDTH), random.randint(0, HEIGHT), random.randint(80, 200)) for _ in range(n)]


def draw_orbit(surface, center, radius, color=(40, 40, 60)):
    pygame.draw.circle(surface, color, center, radius, 1)


def draw_sun(surface, pos):
    # Glow layers
    for r, alpha in [(38, 30), (28, 60), (20, 120)]:
        glow = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*YELLOW, alpha), (r, r), r)
        surface.blit(glow, (pos[0] - r, pos[1] - r))
    pygame.draw.circle(surface, YELLOW, pos, 16)
    pygame.draw.circle(surface, (255, 245, 180), pos, 10)


def draw_rings(surface, pos, planet):
    rx, ry = planet["radius"] + 12, 5
    ring_color = (200, 180, 120, 160)
    ring_surf = pygame.Surface((rx * 2 + 4, ry * 2 + 4), pygame.SRCALPHA)
    pygame.draw.ellipse(ring_surf, ring_color, (0, 0, rx * 2 + 4, ry * 2 + 4), 3)
    surface.blit(ring_surf, (pos[0] - rx - 2, pos[1] - ry - 2))


def planet_screen_pos(planet):
    cx, cy = SUN_POS
    x = cx + planet["orbit_radius"] * math.cos(planet["angle"])
    y = cy + planet["orbit_radius"] * math.sin(planet["angle"])
    return int(x), int(y)


def draw_info_panel(surface, planet):
    panel_w, panel_h = 220, 220
    px, py = 14, HEIGHT - panel_h - 14
    pygame.draw.rect(surface, PANEL_BG, (px, py, panel_w, panel_h), border_radius=10)
    pygame.draw.rect(surface, planet["color"], (px, py, panel_w, panel_h), 1, border_radius=10)

    name_surf = font_large.render(planet["name"], True, planet["color"])
    surface.blit(name_surf, (px + 12, py + 10))

    for i, line in enumerate(planet["info"]):
        col = MUTED if i > 0 else WHITE
        txt = font_tiny.render(line, True, col)
        surface.blit(txt, (px + 12, py + 36 + i * 22))


def draw_hud(surface):
    # Speed indicator
    label = font_small.render(f"Speed: {speed_multiplier:.1f}x", True, MUTED)
    surface.blit(label, (WIDTH - 140, 14))

    pause_text = "PAUSED" if paused else "RUNNING"
    pcol = (200, 80, 80) if paused else (80, 200, 120)
    ps = font_small.render(pause_text, True, pcol)
    surface.blit(ps, (WIDTH - 140, 34))

    controls = [
        "[ SPACE ] pause",
        "[  +/-  ] speed",
        "[   L   ] labels",
        "[ click ] select",
        "[  ESC  ] deselect",
    ]
    for i, line in enumerate(controls):
        s = font_tiny.render(line, True, (70, 70, 90))
        surface.blit(s, (WIDTH - 140, HEIGHT - 120 + i * 19))


def draw_loading_screen(progress: float, status: str):
    """Draw the loading screen. progress is 0.0 – 1.0."""
    screen.fill(BLACK)

    # Starfield (static during load)
    for x, y, b in loading_stars:
        c = int(b)
        pygame.draw.circle(screen, (c, c, c), (x, y), 1)

    # Animated mini sun
    t = pygame.time.get_ticks() / 1000.0
    sun_x = WIDTH // 2
    sun_y = HEIGHT // 2 - 80
    for r, alpha in [(44, 20), (32, 50), (22, 110)]:
        glow = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pulse = int(alpha * (0.85 + 0.15 * math.sin(t * 3)))
        pygame.draw.circle(glow, (*YELLOW, pulse), (r, r), r)
        screen.blit(glow, (sun_x - r, sun_y - r))
    pygame.draw.circle(screen, YELLOW, (sun_x, sun_y), 18)
    pygame.draw.circle(screen, (255, 245, 180), (sun_x, sun_y), 11)

    # Small orbiting dot around the sun
    dot_angle = t * 3.0
    dot_x = int(sun_x + 38 * math.cos(dot_angle))
    dot_y = int(sun_y + 38 * math.sin(dot_angle))
    pygame.draw.circle(screen, (70, 130, 200), (dot_x, dot_y), 5)
    pygame.draw.circle(screen, (40, 40, 70), (sun_x, sun_y), 38, 1)

    # Title
    title_surf = font_title.render("PyPlanetSysGame", True, WHITE)
    tx = WIDTH // 2 - title_surf.get_width() // 2
    screen.blit(title_surf, (tx, HEIGHT // 2))

    # Tagline
    tag = font_sub.render("A solar system simulator", True, MUTED)
    screen.blit(tag, (WIDTH // 2 - tag.get_width() // 2, HEIGHT // 2 + 60))

    # Progress bar
    bar_w, bar_h = 300, 6
    bar_x = WIDTH // 2 - bar_w // 2
    bar_y = HEIGHT // 2 + 100
    pygame.draw.rect(screen, (30, 30, 50), (bar_x, bar_y, bar_w, bar_h), border_radius=3)
    fill_w = int(bar_w * min(progress, 1.0))
    if fill_w > 0:
        pygame.draw.rect(screen, YELLOW, (bar_x, bar_y, fill_w, bar_h), border_radius=3)

    # Status text
    st = font_tiny.render(status, True, MUTED)
    screen.blit(st, (WIDTH // 2 - st.get_width() // 2, bar_y + 16))

    pygame.display.flip()


# --- Loading sequence ---
import random as _rand
loading_stars = [(_rand.randint(0, WIDTH), _rand.randint(0, HEIGHT), _rand.randint(80, 200)) for _ in range(250)]

load_steps = [
    (0.15, "Igniting the sun..."),
    (0.35, "Placing planets in orbit..."),
    (0.55, "Scattering asteroids..."),
    (0.70, "Calibrating gravity..."),
    (0.85, "Polishing Saturn's rings..."),
    (1.00, "Ready for launch!"),
]

for target_progress, status in load_steps:
    start_progress = 0.0 if load_steps.index((target_progress, status)) == 0 else load_steps[load_steps.index((target_progress, status)) - 1][0]
    step_duration = 1.2  # seconds per step
    step_start = pygame.time.get_ticks()
    while True:
        elapsed = (pygame.time.get_ticks() - step_start) / 1000.0
        frac = min(elapsed / step_duration, 1.0)
        progress = start_progress + (target_progress - start_progress) * frac
        draw_loading_screen(progress, status)
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
        if frac >= 1.0:
            break

# Brief pause on "Ready for launch!"
ready_start = pygame.time.get_ticks()
while pygame.time.get_ticks() - ready_start < 600:
    draw_loading_screen(1.0, "Ready for launch!")
    clock.tick(60)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit(); sys.exit()

stars = generate_stars(250)

running = True
while running:
    dt = clock.tick(60) / 1000.0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                selected_planet = None
            elif event.key == pygame.K_SPACE:
                paused = not paused
            elif event.key in (pygame.K_PLUS, pygame.K_EQUALS):
                speed_multiplier = min(10.0, round(speed_multiplier + 0.5, 1))
            elif event.key == pygame.K_MINUS:
                speed_multiplier = max(0.1, round(speed_multiplier - 0.5, 1))
            elif event.key == pygame.K_l:
                show_labels = not show_labels
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            hit = None
            for p in PLANETS:
                px, py = planet_screen_pos(p)
                if math.hypot(mx - px, my - py) <= p["radius"] + 6:
                    hit = p
                    break
            selected_planet = hit

    # Update angles
    if not paused:
        for p in PLANETS:
            p["angle"] += p["speed"] * 0.005 * speed_multiplier * dt * 60

    # Draw
    screen.fill(BLACK)
    draw_stars(screen, stars)

    for p in PLANETS:
        highlight = selected_planet and selected_planet["name"] == p["name"]
        orbit_col = (60, 60, 80) if highlight else (30, 30, 50)
        draw_orbit(screen, SUN_POS, p["orbit_radius"], orbit_col)

    draw_sun(screen, SUN_POS)

    for p in PLANETS:
        px, py = planet_screen_pos(p)
        highlight = selected_planet and selected_planet["name"] == p["name"]

        if p.get("has_rings"):
            draw_rings(screen, (px, py), p)

        if highlight:
            pygame.draw.circle(screen, WHITE, (px, py), p["radius"] + 5, 1)

        pygame.draw.circle(screen, p["color"], (px, py), p["radius"])

        if show_labels:
            lbl = font_tiny.render(p["name"], True, MUTED)
            screen.blit(lbl, (px + p["radius"] + 4, py - 8))

    if selected_planet:
        draw_info_panel(screen, selected_planet)

    draw_hud(screen)
    pygame.display.flip()

pygame.quit()
sys.exit()