import pygame
import random

# Инициализация
pygame.init()
WIDTH, HEIGHT = 1100, 750
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Trash Hunter RPG: Система веса и обмена")
font = pygame.font.SysFont("Arial", 18)
bold_font = pygame.font.SysFont("Arial", 22, bold=True)

# Характеристики персонажей
CHARACTERS = {
    "БОМЖ": {"speed": 5, "max_weight": 40.0, "color": (139, 69, 19)},
    "ШКОЛЬНИК": {"speed": 4, "max_weight": 12.0, "color": (30, 144, 255)}
}

# Предметы: Название, [Цена, Вес кг]
ITEMS_DB = {
    "Ноутбук": [4000, 2.5], "Медь": [800, 5.0], "Iphone": [2500, 0.2], 
    "Чайник": [300, 1.0], "Монитор": [1200, 6.0], "Лом": [150, 10.0],
    "Стир. машина": [5000, 35.0], "Батарея": [1000, 15.0]
}

class Item:
    def __init__(self, name):
        self.name = name
        self.price, self.weight = ITEMS_DB[name]
        self.selected = False
        self.ui_rect = pygame.Rect(0, 0, 0, 0)

class NPC:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 35, 35)
        self.inventory = [Item(random.choice(list(ITEMS_DB.keys()))) for _ in range(2)]

# Настройки текущей сессии
current_role = "БОМЖ" # Можно сменить на "ШКОЛЬНИК"
stats = CHARACTERS[current_role]
player_rect = pygame.Rect(WIDTH//2, HEIGHT//2, 30, 30)
my_inv = [Item("Чайник")]
npcs = [NPC(200, 200), NPC(800, 500)]
trading_with = None
msg = f"Роль: {current_role}. Управление: Стрелки. E - поиск, T - торговля"

def get_total_weight(inventory):
    return sum(item.weight for item in inventory)

def draw_trade_menu(npc):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 220))
    screen.blit(overlay, (0,0))
    pygame.draw.rect(screen, (40, 40, 45), (200, 100, 700, 550))
    
    # Мой инвентарь
    cur_w = get_total_weight(my_inv)
    screen.blit(bold_font.render(f"ТВОЙ ВЕС: {cur_w:.1f}/{stats['max_weight']} кг", True, (100, 255, 100)), (250, 180))
    for i, item in enumerate(my_inv):
        color = (255, 215, 0) if item.selected else (200, 200, 200)
        rect = pygame.Rect(250, 220 + i*35, 280, 30)
        pygame.draw.rect(screen, (60, 60, 65) if not item.selected else (80, 70, 20), rect)
        screen.blit(font.render(f"{item.name} ({item.weight}кг) - ${item.price}", True, color), (260, 225 + i*35))
        item.ui_rect = rect

    # Инвентарь NPC
    screen.blit(bold_font.render("ИНВЕНТАРЬ NPC:", True, (255, 100, 100)), (600, 180))
    for i, item in enumerate(npc.inventory):
        color = (255, 215, 0) if item.selected else (200, 200, 200)
        rect = pygame.Rect(600, 220 + i*35, 250, 30)
        pygame.draw.rect(screen, (60, 60, 65) if not item.selected else (80, 70, 20), rect)
        screen.blit(font.render(f"{item.name} ({item.weight}кг)", True, color), (610, 225 + i*35))
        item.ui_rect = rect

    # Расчет логики обмена
    my_sel = [i for i in my_inv if i.selected]
    his_sel = [i for i in npc.inventory if i.selected]
    my_sum = sum(i.price for i in my_sel)
    his_sum = sum(i.price for i in his_sel)
    future_w = cur_w - sum(i.weight for i in my_sel) + sum(i.weight for i in his_sel)
    
    can_trade = his_sel and my_sum >= his_sum and future_w <= stats['max_weight']
    
    if future_w > stats['max_weight']:
        status_txt = f"ПЕРЕГРУЗ! БУДЕТ {future_w:.1f} кг"
        status_clr = (255, 50, 50)
    elif my_sum < his_sum:
        status_txt = f"НУЖНО ДОБАВИТЬ ТОВАРА НА ${his_sum - my_sum}"
        status_clr = (255, 50, 50)
    elif not his_sel:
        status_txt = "ВЫБЕРИ, ЧТО ХОЧЕШЬ ЗАБРАТЬ"
        status_clr = (200, 200, 200)
    else:
        status_txt = "ЖМИ ENTER ДЛЯ ОБМЕНА"
        status_clr = (0, 255, 0)

    screen.blit(bold_font.render(status_txt, True, status_clr), (420, 620))
    screen.blit(font.render("ESC - Выход", True, (150, 150, 150)), (210, 110))

# Главный цикл
running = True
clock = pygame.time.Clock()

while running:
    screen.fill((25, 25, 30))
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        if trading_with:
            if event.type == pygame.MOUSEBUTTONDOWN:
                for i in my_inv + trading_with.inventory:
                    if i.ui_rect.collidepoint(event.pos):
                        i.selected = not i.selected
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    trading_with = None
                if event.key == pygame.K_RETURN:
                    my_sel = [i for i in my_inv if i.selected]
                    his_sel = [i for i in trading_with.inventory if i.selected]
                    f_w = get_total_weight(my_inv) - sum(i.weight for i in my_sel) + sum(i.weight for i in his_sel)
                    if his_sel and sum(i.price for i in my_sel) >= sum(i.price for i in his_sel) and f_w <= stats['max_weight']:
                        for i in my_sel: my_inv.remove(i); trading_with.inventory.append(i); i.selected = False
                        for i in his_sel: trading_with.inventory.remove(i); my_inv.append(i); i.selected = False
                        trading_with = None
                        msg = "Обмен совершен!"
        else:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_e:
                    item_name = random.choice(list(ITEMS_DB.keys()))
                    new_item = Item(item_name)
                    if get_total_weight(my_inv) + new_item.weight <= stats['max_weight']:
                        my_inv.append(new_item)
                        msg = f"Нашел {item_name} ({new_item.weight} кг)"
                    else:
                        msg = "СЛИШКОМ ТЯЖЕЛО!"
                if event.key == pygame.K_t:
                    for n in npcs:
                        if player_rect.colliderect(n.rect):
                            trading_with = n
                            for itm in my_inv + n.inventory: itm.selected = False

    # Управление
    if not trading_with:
        keys = pygame.key.get_pressed()
        curr_w = get_total_weight(my_inv)
        speed = stats['speed']
        if curr_w > stats['max_weight'] * 0.8: speed //= 2 # Замедление
        if keys[pygame.K_LEFT]: player_rect.x -= speed
        if keys[pygame.K_RIGHT]: player_rect.x += speed
        if keys[pygame.K_UP]: player_rect.y -= speed
        if keys[pygame.K_DOWN]: player_rect.y += speed

    # Отрисовка мира
    for n in npcs: pygame.draw.rect(screen, (220, 220, 220), n.rect)
    pygame.draw.rect(screen, stats['color'], player_rect)
    
    # UI
    tw = get_total_weight(my_inv)
    w_color = (255, 50, 50) if tw > stats['max_weight'] * 0.9 else (255, 255, 255)
    screen.blit(font.render(f"Вес: {tw:.1f} / {stats['max_weight']} кг", True, w_color), (20, HEIGHT - 40))
    screen.blit(font.render(msg, True, (255,255,255)), (WIDTH//2 - 150, 20))

    if trading_with:
        draw_trade_menu(trading_with)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
