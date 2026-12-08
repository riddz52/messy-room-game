
import pygame
import os
import random
import math

pygame.init()

WIDTH = 624
HEIGHT = 417

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Messy Room")
clock = pygame.time.Clock()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

FURNITURE_FOLDER = os.path.join(BASE_DIR, "furniture")
ITEMS_FOLDER = os.path.join(BASE_DIR, "items")
SOUNDS_FOLDER = os.path.join(BASE_DIR, "sounds")

def load_furniture(filename, size=None):
    path = os.path.join(FURNITURE_FOLDER, filename)
    try:
        image = pygame.image.load(path).convert_alpha()
        if size:
            image = pygame.transform.scale(image, size)
        return image
    except (pygame.error, FileNotFoundError) as e:
        print("Could not load furniture:", path)
        print(e)
        return None

def load_item(filename, size=None):
    path = os.path.join(ITEMS_FOLDER, filename)
    try:
        image = pygame.image.load(path).convert_alpha()
        if size:
            image = pygame.transform.scale(image, size)
        return image
    except (pygame.error, FileNotFoundError) as e:
        print("Could not load item:", path)
        print(e)
        return None

room_path = os.path.join(BASE_DIR, "Empty Room.jpg")

try:
    room_img = pygame.image.load(room_path).convert()
    room_img = pygame.transform.scale(room_img, (WIDTH, HEIGHT))
except (pygame.error, FileNotFoundError) as e:
    print("Could not load:", room_path)
    print(e)
    room_img = None

bed_img = load_furniture("bed.jpg", (190, 190))
desk_img = load_furniture("desk.jpg", (150, 150))
cupboard_img = load_furniture("cupboard.jpg", (200, 200))
dustbin_img = load_furniture("dustbin.jpg", (60, 60))
window_img = load_furniture("window.jpg", (120, 120))

player_img = load_furniture("player.jpg", (100, 100))

PLAYER_WIDTH = 50
PLAYER_HEIGHT = 50
PLAYER_SPEED = 3

player_x = 280
player_y = 330

bed_x = 250
bed_y = 200

desk_x = 130
desk_y = 150

cupboard_x = 400
cupboard_y = 120

window_x = (WIDTH - 120) // 2
window_y = 100

dustbin_x = 100
dustbin_y = 260

TIME_LIMIT = 60
start_time = pygame.time.get_ticks()
game_over = False
victory_played = False

def get_remaining_time():
    elapsed_time = (pygame.time.get_ticks() - start_time) // 1000
    remaining_time = TIME_LIMIT - elapsed_time
    if remaining_time < 0:
        remaining_time = 0
    return remaining_time

score = 0
CORRECT_POINTS = 10
WRONG_POINTS = 5

def load_sound(filename):
    path = os.path.join(SOUNDS_FOLDER, filename)
    try:
        return pygame.mixer.Sound(path)
    except (pygame.error, FileNotFoundError) as e:
        print("Could not load sound:", path)
        print(e)
        return None

try:
    pygame.mixer.init()
    pickup_sound = load_sound("pick_up.mp3")
    drop_sound = load_sound("drop.mp3")
    success_sound = load_sound("success.mp3")
    victory_sound = load_sound("victory.mp3")
    wrong_sound = load_sound("wrong_drop.mp3")
    bounce_sound = load_sound("bounce.mp3")
except pygame.error:
    pickup_sound = None
    drop_sound = None
    success_sound = None
    victory_sound = None
    wrong_sound = None
    bounce_sound = None

ITEM_SIZE = 45

item_files = {
    "blue_book": "blue_book.jpg",
    "red_book": "red_book.jpg",
    "green_book": "green_book.jpg",
    "t_shirt": "t_shirt.jpg",
    "white_sock": "white_sock.jpg",
    "purple_sock": "purple_sock.jpg",
    "banana_peel": "banana_peel.jpg",
    "empty_bottle": "empty_bottle.jpg",
    "crumbled_paper": "crumbled_paper.jpg",
    "soccer_ball": "soccer_ball.jpg",
    "teddy_bear": "teddy_bear.png"
}

item_images = {}

for name, filename in item_files.items():
    item_images[name] = load_item(filename, (ITEM_SIZE, ITEM_SIZE))

furniture_rects = [
    pygame.Rect(bed_x, bed_y, 190, 190),
    pygame.Rect(desk_x, desk_y, 150, 150),
    pygame.Rect(cupboard_x, cupboard_y, 200, 200),
    pygame.Rect(dustbin_x, dustbin_y, 60, 60),
    pygame.Rect(window_x, window_y, 120, 120)
]

def random_item_position():
    while True:
        x = random.randint(10, WIDTH - ITEM_SIZE - 10)
        y = random.randint(60, HEIGHT - ITEM_SIZE - 10)
        new_rect = pygame.Rect(x, y, ITEM_SIZE, ITEM_SIZE)
        collision = False

        for furniture in furniture_rects:
            if new_rect.colliderect(furniture):
                collision = True
                break

        if not collision:
            return [x, y]

items = {}

for name in item_files:
    items[name] = {
        "image": item_images[name],
        "position": random_item_position(),
        "cleaned": False,
        "velocity_y": 0,
        "falling": False
    }

item_destination = {
    "blue_book": "desk",
    "red_book": "desk",
    "green_book": "desk",
    "t_shirt": "cupboard",
    "white_sock": "cupboard",
    "purple_sock": "cupboard",
    "soccer_ball": "bed",
    "teddy_bear": "bed",
    "banana_peel": "dustbin",
    "empty_bottle": "dustbin",
    "crumbled_paper": "dustbin"
}

destination_rects = {
    "bed": pygame.Rect(bed_x, bed_y, 190, 190),
    "desk": pygame.Rect(desk_x, desk_y, 150, 150),
    "cupboard": pygame.Rect(cupboard_x, cupboard_y, 200, 200),
    "dustbin": pygame.Rect(dustbin_x, dustbin_y, 60, 60)
}

carrying_item = None
sparkles = []

def create_sparkles(x, y):
    for _ in range(20):
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(1.5, 4)

        sparkles.append({
            "x": x,
            "y": y,
            "vx": math.cos(angle) * speed,
            "vy": math.sin(angle) * speed,
            "life": 30,
            "size": random.randint(2, 5)
        })

def update_sparkles():
    for sparkle in sparkles[:]:
        sparkle["x"] += sparkle["vx"]
        sparkle["y"] += sparkle["vy"]
        sparkle["vy"] += 0.05
        sparkle["life"] -= 1

        if sparkle["life"] <= 0:
            sparkles.remove(sparkle)

def draw_sparkles():
    for sparkle in sparkles:
        life = sparkle["life"]
        alpha = int((life / 30) * 255)
        size = sparkle["size"]

        sparkle_surface = pygame.Surface(
            (size * 4, size * 4),
            pygame.SRCALPHA
        )

        center = (size * 2, size * 2)

        pygame.draw.line(
            sparkle_surface,
            (255, 255, 255, alpha),
            (center[0] - size * 2, center[1]),
            (center[0] + size * 2, center[1]),
            2
        )

        pygame.draw.line(
            sparkle_surface,
            (255, 255, 255, alpha),
            (center[0], center[1] - size * 2),
            (center[0], center[1] + size * 2),
            2
        )

        screen.blit(
            sparkle_surface,
            (
                int(sparkle["x"] - size * 2),
                int(sparkle["y"] - size * 2)
            )
        )

font = pygame.font.SysFont("Arial", 18, bold=True)
small_font = pygame.font.SysFont("Arial", 14)
win_font = pygame.font.SysFont("Arial", 48, bold=True)

def get_player_rect():
    return pygame.Rect(
        int(player_x),
        int(player_y),
        PLAYER_WIDTH,
        PLAYER_HEIGHT
    )

def find_nearby_item():
    player_rect = get_player_rect()
    closest_item = None
    closest_distance = float("inf")

    for name, item in items.items():
        if item["cleaned"]:
            continue

        if item["image"] is None:
            continue

        if item["falling"]:
            continue

        x, y = item["position"]

        item_rect = pygame.Rect(
            int(x),
            int(y),
            ITEM_SIZE,
            ITEM_SIZE
        )

        detection_rect = item_rect.inflate(30, 30)

        if player_rect.colliderect(detection_rect):
            distance = math.dist(
                player_rect.center,
                item_rect.center
            )

            if distance < closest_distance:
                closest_distance = distance
                closest_item = name

    return closest_item

def move_player():
    global player_x
    global player_y

    keys = pygame.key.get_pressed()
    dx = 0
    dy = 0

    if keys[pygame.K_w] or keys[pygame.K_UP]:
        dy -= PLAYER_SPEED

    if keys[pygame.K_s] or keys[pygame.K_DOWN]:
        dy += PLAYER_SPEED

    if keys[pygame.K_a] or keys[pygame.K_LEFT]:
        dx -= PLAYER_SPEED

    if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
        dx += PLAYER_SPEED

    if dx != 0 and dy != 0:
        dx *= 0.707
        dy *= 0.707

    player_x += dx
    player_y += dy

    player_x = max(
        0,
        min(player_x, WIDTH - PLAYER_WIDTH)
    )

    player_y = max(
        0,
        min(player_y, HEIGHT - PLAYER_HEIGHT)
    )

def correct_drop(name):
    if name not in item_destination:
        return False

    destination_name = item_destination[name]
    destination = destination_rects[destination_name]

    x, y = items[name]["position"]

    item_rect = pygame.Rect(
        int(x),
        int(y),
        ITEM_SIZE,
        ITEM_SIZE
    )

    return destination.colliderect(item_rect)

def pickup_item(name):
    global carrying_item

    carrying_item = name
    items[name]["falling"] = False
    items[name]["velocity_y"] = 0

    if pickup_sound:
        pickup_sound.play()

def drop_item():
    global carrying_item
    global score

    if carrying_item is None:
        return

    name = carrying_item

    if correct_drop(name):
        destination_name = item_destination[name]
        destination = destination_rects[destination_name]

        items[name]["position"][0] = (
            destination.centerx - ITEM_SIZE // 2
        )

        items[name]["position"][1] = (
            destination.centery - ITEM_SIZE // 2
        )

        items[name]["cleaned"] = True
        items[name]["falling"] = False
        items[name]["velocity_y"] = 0

        create_sparkles(
            destination.centerx,
            destination.centery
        )

        score += CORRECT_POINTS
        carrying_item = None

        if drop_sound:
            drop_sound.play()

        if success_sound:
            success_sound.stop()
            success_sound.play()

        print(
            "CORRECT:",
            name,
            "+",
            CORRECT_POINTS,
            "points"
        )

    else:
        carrying_item = None
        score -= WRONG_POINTS

        if score < 0:
            score = 0

        x, y = items[name]["position"]

        x = max(
            5,
            min(x, WIDTH - ITEM_SIZE - 5)
        )

        y = max(
            50,
            min(y, HEIGHT - ITEM_SIZE - 5)
        )

        items[name]["position"] = [x, y]
        items[name]["falling"] = True
        items[name]["velocity_y"] = 1

        if wrong_sound:
            wrong_sound.play()

        print(
            "WRONG:",
            name,
            "-",
            WRONG_POINTS,
            "points",
            "| Score:",
            score
        )

def update_carried_item():
    if carrying_item is None:
        return

    item = items[carrying_item]

    item["position"][0] = (
        int(player_x) + PLAYER_WIDTH // 2 - ITEM_SIZE // 2
    )

    item["position"][1] = (
        int(player_y) + PLAYER_HEIGHT // 2 - ITEM_SIZE // 2
    )

def update_falling_items():
    for name, item in items.items():
        if not item["falling"]:
            continue

        if item["cleaned"]:
            continue

        item["velocity_y"] += 0.35
        item["position"][1] += item["velocity_y"]

        floor_y = HEIGHT - ITEM_SIZE - 5

        if item["position"][1] >= floor_y:
            item["position"][1] = floor_y

            if abs(item["velocity_y"]) > 1:
                item["velocity_y"] *= -0.45

                if bounce_sound:
                    bounce_sound.play()
            else:
                item["velocity_y"] = 0
                item["falling"] = False

def draw_room():
    if room_img:
        screen.blit(room_img, (0, 0))
    else:
        screen.fill((220, 220, 220))

    if window_img:
        screen.blit(window_img, (window_x, window_y))

    if bed_img:
        screen.blit(bed_img, (bed_x, bed_y))

    if desk_img:
        screen.blit(desk_img, (desk_x, desk_y))

    if cupboard_img:
        screen.blit(cupboard_img, (cupboard_x, cupboard_y))

    if dustbin_img:
        screen.blit(dustbin_img, (dustbin_x, dustbin_y))

    for name, item in items.items():
        if item["cleaned"]:
            continue

        image = item["image"]

        if image:
            x, y = item["position"]
            screen.blit(image, (int(x), int(y)))

    if player_img:
        screen.blit(
            player_img,
            (int(player_x), int(player_y))
        )

def draw_ui():
    global game_over
    global victory_played

    cleaned_count = 0

    for item in items.values():
        if item["cleaned"]:
            cleaned_count += 1

    remaining_time = get_remaining_time()

    minutes = remaining_time // 60
    seconds = remaining_time % 60

    timer_text = font.render(
        f"Time: {minutes:02d}:{seconds:02d}",
        True,
        (0, 0, 0)
    )

    screen.blit(
        timer_text,
        (WIDTH - 115, 10)
    )

    score_text = font.render(
        f"Score: {score}",
        True,
        (0, 0, 0)
    )

    screen.blit(
        score_text,
        (10, 10)
    )

    cleaned_text = small_font.render(
        f"Cleaned: {cleaned_count}/{len(items)}",
        True,
        (0, 0, 0)
    )

    screen.blit(
        cleaned_text,
        (10, 35)
    )

    if cleaned_count == len(items):
        game_over = True

        if not victory_played:
            if victory_sound:
                victory_sound.play()

            victory_played = True

        overlay = pygame.Surface(
            (WIDTH, HEIGHT),
            pygame.SRCALPHA
        )

        overlay.fill((0, 0, 0, 160))
        screen.blit(overlay, (0, 0))

        win_text = win_font.render(
            "YOU WON!",
            True,
            (255, 255, 255)
        )

        win_rect = win_text.get_rect(
            center=(WIDTH // 2, 135)
        )

        screen.blit(win_text, win_rect)

        cleaned_message = font.render(
            "Room completely cleaned!",
            True,
            (255, 255, 255)
        )

        cleaned_rect = cleaned_message.get_rect(
            center=(WIDTH // 2, 195)
        )

        screen.blit(
            cleaned_message,
            cleaned_rect
        )

        final_score_text = font.render(
            f"Final Score: {score}",
            True,
            (255, 255, 255)
        )

        final_score_rect = final_score_text.get_rect(
            center=(WIDTH // 2, 230)
        )

        screen.blit(
            final_score_text,
            final_score_rect
        )

        exit_text = small_font.render(
            "Press ESC to exit",
            True,
            (255, 255, 255)
        )

        exit_rect = exit_text.get_rect(
            center=(WIDTH // 2, 270)
        )

        screen.blit(exit_text, exit_rect)
        return

    if remaining_time <= 0:
        game_over = True

        overlay = pygame.Surface(
            (WIDTH, HEIGHT),
            pygame.SRCALPHA
        )

        overlay.fill((0, 0, 0, 160))
        screen.blit(overlay, (0, 0))

        time_text = win_font.render(
            "TIME'S UP!",
            True,
            (255, 80, 80)
        )

        time_rect = time_text.get_rect(
            center=(WIDTH // 2, 135)
        )

        screen.blit(time_text, time_rect)

        score_end_text = font.render(
            f"Final Score: {score}",
            True,
            (255, 255, 255)
        )

        score_end_rect = score_end_text.get_rect(
            center=(WIDTH // 2, 195)
        )

        screen.blit(
            score_end_text,
            score_end_rect
        )

        items_end_text = small_font.render(
            f"You cleaned {cleaned_count}/{len(items)} items",
            True,
            (255, 255, 255)
        )

        items_end_rect = items_end_text.get_rect(
            center=(WIDTH // 2, 225)
        )

        screen.blit(
            items_end_text,
            items_end_rect
        )

        exit_text = small_font.render(
            "Press ESC to exit",
            True,
            (255, 255, 255)
        )

        exit_rect = exit_text.get_rect(
            center=(WIDTH // 2, 265)
        )

        screen.blit(exit_text, exit_rect)
        return

    if carrying_item is None:
        nearby = find_nearby_item()

        if nearby:
            message = (
                "Press E to pick up "
                + nearby.replace("_", " ")
            )
        else:
            message = "WASD / Arrow Keys = Move"
    else:
        destination = item_destination.get(
            carrying_item,
            "unknown"
        )

        message = (
            "Carrying: "
            + carrying_item.replace("_", " ")
            + " -> "
            + destination
        )

    instruction_text = small_font.render(
        message,
        True,
        (0, 0, 0)
    )

    screen.blit(
        instruction_text,
        (10, 55)
    )

running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

            if event.key == pygame.K_e:
                if not game_over:
                    if carrying_item is None:
                        nearby = find_nearby_item()

                        if nearby:
                            pickup_item(nearby)
                    else:
                        drop_item()

    if not game_over:
        move_player()
        update_carried_item()
        update_falling_items()
        update_sparkles()

    draw_room()
    draw_sparkles()
    draw_ui()

    pygame.display.flip()
    clock.tick(60)

pygame.quit()

