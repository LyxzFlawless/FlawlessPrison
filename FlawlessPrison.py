from pygame import *
from random import randint

# Mengatur layar
layar_lebar = 700
layar_tinggi = 500
layar = display.set_mode((layar_lebar, layar_tinggi))
background = transform.scale(image.load('floor22.jpg'), (700, 500))
pygame_icon = image.load("FlawlessE.png")
display.set_icon(pygame_icon)
display.set_caption('Flawless Prison')

# Membuat kelas dasar GameSprite
class GameSprite(sprite.Sprite):
    def __init__(self, player_image, player_x, player_y, size_x, size_y):
        super().__init__()
        self.image = transform.scale(image.load(player_image), (size_x, size_y))
        self.rect = self.image.get_rect()
        self.rect.x = player_x
        self.rect.y = player_y

    def draw(self):
        layar.blit(self.image, (self.rect.x, self.rect.y))

class Player(GameSprite):
    def __init__(self, player_image, player_x, player_y, size_x, size_y, player_x_speed, player_y_speed):
        super().__init__(player_image, player_x, player_y, size_x, size_y)
        self.x_speed = player_x_speed
        self.y_speed = player_y_speed

    def update(self):
        if self.rect.x <= layar_lebar - 80 and self.x_speed > 0 or self.rect.x >= 0 and self.x_speed < 0:
            self.rect.x += self.x_speed
        platforms_touched = sprite.spritecollide(self, barriers, False)
        if self.x_speed > 0:
            for p in platforms_touched:
                self.rect.right = min(self.rect.right, p.rect.left)
        elif self.x_speed < 0:
            for p in platforms_touched:
                self.rect.left = max(self.rect.left, p.rect.right)

        if self.rect.y <= layar_tinggi - 80 and self.y_speed > 0 or self.rect.y >= 0 and self.y_speed < 0:
            self.rect.y += self.y_speed
        platforms_touched = sprite.spritecollide(self, barriers, False)
        if self.y_speed > 0:
            for p in platforms_touched:
                self.y_speed = 0
                if p.rect.top < self.rect.bottom:
                    self.rect.bottom = p.rect.top
        elif self.y_speed < 0:
            for p in platforms_touched:
                self.y_speed = 0
                self.rect.top = max(self.rect.top, p.rect.bottom)

    def fire(self):
        bullet = Bullet("fire.png", self.rect.centerx, self.rect.centery, 40, 20, 40)
        bullets.add(bullet)

class Enemy(GameSprite):
    side = "right"
    def __init__(self, player_image, player_x, player_y, size_x, size_y, player_speed):
        super().__init__(player_image, player_x, player_y, size_x, size_y)
        self.speed = player_speed
        self.hit_count = 0
        self.hit_timer = 0
        self.original_image = self.image
        self.hit_images = [transform.scale(image.load('devastatorhit.png'), (size_x, size_y)), 
                           transform.scale(image.load('devastator.png'), (size_x, size_y))]
        self.hit_animation_index = 0

    def update(self):
        if self.hit_timer > 0:
            self.hit_timer -= 1
            self.image = self.hit_images[self.hit_animation_index]
            if self.hit_timer % 5 == 0:
                self.hit_animation_index = (self.hit_animation_index + 1) % len(self.hit_images)
        else:
            self.image = self.original_image

        if self.rect.x <= 420:
            self.side = "right"
        if self.rect.x >= layar_lebar - 85:
            self.side = "left"
        if self.side == "left":
            self.rect.x -= self.speed
            player_flip = transform.flip(self.image, True, False)
            layar.blit(player_flip, self.rect)
        else:
            self.rect.x += self.speed
            layar.blit(self.image, self.rect)

    def got_hit(self):
        self.hit_count += 1
        self.hit_timer = 20
        if self.hit_count >= 15:
            self.kill()
            barriers.remove(pagar_terkunci)

class Bullet(GameSprite):
    def __init__(self, player_image, player_x, player_y, size_x, size_y, bullet_speed):
        super().__init__(player_image, player_x, player_y, size_x, size_y)
        self.speed = bullet_speed

    def update(self):
        self.rect.x += self.speed
        if self.rect.x > layar_lebar + 10:
            self.kill()
        # Hancurkan peluru jika mengenai barriers (w1, w2, dan pagar)
        if sprite.spritecollide(self, barriers, False):
            self.kill()

class BreakableBarrel(GameSprite):
    def __init__(self, player_image, player_x, player_y, size_x, size_y, health):
        super().__init__(player_image, player_x, player_y, size_x, size_y)
        self.health = health

    def got_hit(self, damage=1):
        self.health -= damage
        if self.health <= 0:
            self.kill()

mixer.init()
barriers = sprite.Group()
w1 = GameSprite('platform2.png', layar_lebar / 2 - layar_lebar / 3, layar_tinggi / 2, 300, 50)
w2 = GameSprite('platform2_v.png', 370, 100, 50, 400)
barriers.add(w1)
barriers.add(w2)

barrels = sprite.Group()
barrels.add(BreakableBarrel('barrelb.png', 300, 180, 90, 90, 3))
barrels.add(BreakableBarrel('barrelb.png', 300, 400, 90, 90, 3))
barrels.add(BreakableBarrel('barrelb.png', 600, 50, 90, 90, 3))
barriers.add(barrels)

pagar_terkunci = sprite.Group()
pagar_terkunci.add(GameSprite('prisonn.png', layar_lebar - 85, layar_tinggi - 100, 80, 90))
barriers.add(pagar_terkunci)

packman = Player('demoli.png', 5, layar_tinggi - 80, 80, 80, 0, 0)
monster = Enemy('devastator.png', layar_lebar - 80, 180, 80, 80, 10)
target = GameSprite('coin.png', layar_lebar - 85, layar_tinggi - 100, 80, 80)
bullets = sprite.Group()
monsters = sprite.Group()
monsters.add(monster)

font.init()
intro = True

mixer.music.load('FlawTheme.mp3')
mixer.music.set_volume(0.2)
mixer.music.play(-1, 0.0)

intro_image = transform.scale(image.load("TitleFP.png"), (800, 1000 // 2))
play_button = transform.scale(image.load("PlayBut.png"), (400, 120))

def draw_text(text, font, color, surface, x, y):
    text_obj = font.render(text, True, color)
    text_rect = text_obj.get_rect(center=(x, y))
    surface.blit(text_obj, text_rect)
    return text_rect

while intro:
    for e in event.get():
        if e.type == QUIT:
            intro = False
            run = False
        elif e.type == MOUSEBUTTONDOWN and e.button == 1:
            if play_button_rect.collidepoint(e.pos):
                mixer.music.stop()
                intro = False

    layar.blit(background, (0, 0))
    layar.blit(intro_image, (0, 0))
    play_button_rect = layar.blit(play_button, (layar_lebar // 2 - play_button.get_width() // 2, layar_tinggi // 2 + 50))
    display.update()
    time.delay(50)

mixer.music.load('FlawTheme.mp3')
mixer.music.set_volume(0.2)
mixer.music.play(-1, 6.0)
fire_sound = mixer.Sound('fireball.mp3')
fire_sound.set_volume(0.2)

run = True
finish = False

while run:
    for e in event.get():
        if e.type == QUIT:
            run = False
        elif e.type == KEYDOWN:
            if e.key == K_LEFT:
                packman.x_speed = -15
            if e.key == K_RIGHT:
                packman.x_speed = 15
            elif e.key == K_UP:
                packman.y_speed = -15
            elif e.key == K_DOWN:
                packman.y_speed = 15
            elif e.key == K_SPACE:
                fire_sound.play()
                packman.fire()
        elif e.type == KEYUP:
            if e.key in (K_LEFT, K_RIGHT):
                packman.x_speed = 0
            elif e.key in (K_UP, K_DOWN):
                packman.y_speed = 0

    if not finish:
        layar.blit(background, (0, 0))
        barrels.draw(layar)
    
        barriers.draw(layar)
        barriers.draw(layar)
        target.draw()
        packman.draw()
        packman.update()
        bullets.update()
        bullets.draw(layar)

        # Peluru mengenai barrel
        barrel_hits = sprite.groupcollide(barrels, bullets, False, True)
        for barrel in barrel_hits:
            barrel.got_hit()

        enemies_hit = sprite.groupcollide(monsters, bullets, False, True)
        for enemy in enemies_hit:
            enemy.got_hit()

        monsters.update()
        sprite.groupcollide(monsters, barriers, True, False)

        if sprite.spritecollide(packman, monsters, False):
            finish = True
            mixer.music.load("Gover.mp3")
            mixer.music.play()
            img = image.load('over.png')
            layar.fill((179, 0, 0))
            layar.blit(transform.scale(img, (layar_tinggi * (img.get_width() // img.get_height()), layar_tinggi)), (90, 0))

        if sprite.collide_rect(packman, target):
            finish = True
            mixer.music.load("vict.mp3")
            mixer.music.play()
            img = image.load('winer.png')
            layar.fill((255, 255, 255))
            layar.blit(transform.scale(img, (layar_lebar, layar_lebar)), (0, 0))

    display.update()
    time.delay(50)
