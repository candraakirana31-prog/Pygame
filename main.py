# Basket Arcade - bergaya game Shmup dari playlist KidsCanCode
import pygame
import math
from os import path

img_dir = path.join(path.dirname(__file__), 'img')
snd_dir = path.join(path.dirname(__file__), 'snd')

WIDTH, HEIGHT, FPS = 480, 600, 60
GRAVITASI = 0.4
LEMPAR = 19.4           # kecepatan awal bola ke atas
RING_Y, RING_R = 170, 34
BOLA_R = 18

WHITE, BLACK = (255, 255, 255), (0, 0, 0)
RED, ORANGE, YELLOW = (230, 50, 40), (240, 130, 35), (255, 230, 0)

pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Basket Arcade!')
clock = pygame.time.Clock()
font_name = pygame.font.match_font('arial')

background = pygame.image.load(path.join(img_dir, 'starfield.png')).convert()


def muat_suara(nama, volume):
    suara = pygame.mixer.Sound(path.join(snd_dir, nama))
    suara.set_volume(volume)
    return suara


suara_lempar = muat_suara('pew.wav', 0.4)
suara_masuk = muat_suara('pow5.wav', 0.7)
suara_luput = muat_suara('expl3.wav', 0.3)
pygame.mixer.music.load(path.join(snd_dir, 'tgfcoder-FrozenJam-SeamlessLoop.ogg'))
pygame.mixer.music.set_volume(0.3)


def draw_text(surf, text, size, x, y, color=WHITE):
    font = pygame.font.Font(font_name, size)
    gambar = font.render(text, True, color)
    surf.blit(gambar, gambar.get_rect(midtop=(x, y)))


def gambar_bola(surf, x, y, r):
    pygame.draw.circle(surf, ORANGE, (x, y), r)
    pygame.draw.circle(surf, BLACK, (x, y), r, 2)
    pygame.draw.line(surf, BLACK, (x - r, y), (x + r, y), 2)
    pygame.draw.line(surf, BLACK, (x, y - r), (x, y + r), 2)
    pygame.draw.arc(surf, BLACK, (x - r * 1.7, y - r, r * 1.4, r * 2), -0.9, 0.9, 2)
    pygame.draw.arc(surf, BLACK, (x + r * 0.3, y - r, r * 1.4, r * 2), 2.2, 4.1, 2)


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((56, 60), pygame.SRCALPHA)
        pygame.draw.circle(self.image, (240, 190, 140), (28, 13), 12)             # kepala
        pygame.draw.rect(self.image, RED, (14, 24, 28, 22), border_radius=5)      # baju
        pygame.draw.rect(self.image, WHITE, (16, 45, 10, 14))                     # kaki
        pygame.draw.rect(self.image, WHITE, (30, 45, 10, 14))
        pygame.draw.line(self.image, (240, 190, 140), (15, 28), (5, 8), 6)        # tangan ke atas
        pygame.draw.line(self.image, (240, 190, 140), (41, 28), (51, 8), 6)
        self.rect = self.image.get_rect(midbottom=(WIDTH // 2, HEIGHT - 8))

    def update(self):
        speedx = 0
        keystate = pygame.key.get_pressed()
        if keystate[pygame.K_LEFT]:
            speedx = -7
        if keystate[pygame.K_RIGHT]:
            speedx = 7
        self.rect.x += speedx
        self.rect.clamp_ip(screen.get_rect())


class Hoop:
    def __init__(self):
        self.x = WIDTH // 2
        self.speedx = 0
        self.goyang = 0

    def update(self):
        self.x += self.speedx
        if self.x < 60 or self.x > WIDTH - 60:
            self.speedx *= -1
        self.goyang = max(0, self.goyang - 1)

    def draw_belakang(self, surf):
        papan = pygame.Rect(0, 0, 130, 86)
        papan.midbottom = (self.x, RING_Y - 2)
        pygame.draw.rect(surf, WHITE, papan)
        pygame.draw.rect(surf, (90, 90, 110), papan, 5)
        pygame.draw.rect(surf, RED, (self.x - 24, RING_Y - 44, 48, 36), 4)

    def draw_depan(self, surf):
        ayun = math.sin(self.goyang) * 5 if self.goyang else 0
        atas = [(self.x - RING_R + i * RING_R / 2.5, RING_Y + 4) for i in range(6)]
        bawah = [(self.x - 20 + i * 8 + ayun, RING_Y + 46) for i in range(6)]
        for i in range(5):
            pygame.draw.line(surf, (200, 200, 200), atas[i], bawah[i + 1], 2)
            pygame.draw.line(surf, (200, 200, 200), atas[i + 1], bawah[i], 2)
        pygame.draw.ellipse(surf, RED, (self.x - RING_R - 3, RING_Y - 7, RING_R * 2 + 6, 15), 5)


class Ball(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((BOLA_R * 2 + 2, BOLA_R * 2 + 2), pygame.SRCALPHA)
        gambar_bola(self.image, BOLA_R + 1, BOLA_R + 1, BOLA_R)
        self.rect = self.image.get_rect(center=(x, y))
        self.x, self.y = float(x), float(y)
        self.vx, self.vy = 0.0, -LEMPAR
        self.hasil = None       # None, 'masuk', atau 'luput'

    def update(self):
        y_lama = self.y
        self.vy += GRAVITASI
        self.x += self.vx
        self.y += self.vy
        # ring hanya bisa disentuh saat bola turun
        if self.vy > 0 and self.hasil is None:
            for tepi in (hoop.x - RING_R, hoop.x + RING_R):
                selisih = pygame.math.Vector2(self.x - tepi, self.y - RING_Y)
                if 0 < selisih.length() < BOLA_R + 3:
                    normal = selisih.normalize()
                    laju = pygame.math.Vector2(self.vx, self.vy)
                    if laju.dot(normal) < 0:
                        laju -= normal * laju.dot(normal) * 1.6
                        self.vx, self.vy = laju
                    self.x = tepi + normal.x * (BOLA_R + 3)
                    self.y = RING_Y + normal.y * (BOLA_R + 3)
            if y_lama < RING_Y <= self.y:
                if abs(self.x - hoop.x) < RING_R - 4:
                    self.hasil = 'masuk'
                    self.vx, self.x = 0.0, float(hoop.x)
        if self.hasil == 'masuk' and self.y < RING_Y + 60:
            self.x = float(hoop.x)       # bola ikut jaring
        if self.y > HEIGHT + BOLA_R and self.hasil is None:
            self.hasil = 'luput'
        self.rect.center = (round(self.x), round(self.y))


def layar_awal(judul, keterangan):
    screen.blit(background, (0, 0))
    draw_text(screen, judul, 54, WIDTH // 2, HEIGHT // 4)
    gambar_bola(screen, WIDTH // 2, HEIGHT // 2 - 40, 34)
    draw_text(screen, keterangan, 26, WIDTH // 2, HEIGHT // 2 + 30)
    draw_text(screen, 'Panah: geser    Spasi: lempar', 22, WIDTH // 2, HEIGHT // 2 + 75)
    draw_text(screen, 'Tekan ENTER', 20, WIDTH // 2, HEIGHT * 3 // 4)


pygame.mixer.music.play(loops=-1)
player, hoop, ball = Player(), Hoop(), None
all_sprites = pygame.sprite.Group(player)
score, nyawa, pesan, lama_pesan = 0, 3, '', 0
status = 'awal'
running = True

while running:
    clock.tick(FPS)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN and status != 'main':
                player, hoop, ball = Player(), Hoop(), None
                all_sprites = pygame.sprite.Group(player)
                score, nyawa, lama_pesan = 0, 3, 0
                status = 'main'
            elif event.key == pygame.K_SPACE and status == 'main' and ball is None:
                ball = Ball(player.rect.centerx, player.rect.top - 10)
                all_sprites.add(ball)
                suara_lempar.play()

    if status == 'main':
        hoop.update()
        all_sprites.update()
        lama_pesan -= 1

        if ball and ball.hasil == 'masuk' and ball.y > RING_Y + 70 and ball.alive():
            score += 1
            suara_masuk.play()
            hoop.goyang = 20
            pesan, lama_pesan = 'MASUK!', 45
            # makin tinggi skor, ring makin cepat
            if score >= 3:
                arah = 1 if hoop.speedx >= 0 else -1
                hoop.speedx = arah * min(5, 1 + (score - 3) * 0.35)
            ball.kill()
            ball = None
        elif ball and ball.hasil == 'luput':
            nyawa -= 1
            suara_luput.play()
            pesan, lama_pesan = 'LUPUT!', 45
            ball.kill()
            ball = None
            if nyawa == 0:
                status = 'kalah'

    if status == 'awal':
        layar_awal('BASKET ARCADE!', 'Masukkan bola ke ring')
    elif status == 'kalah':
        layar_awal('GAME OVER', f'Skor kamu: {score}')
    else:
        screen.blit(background, (0, 0))
        hoop.draw_belakang(screen)
        all_sprites.draw(screen)
        if ball is None:
            gambar_bola(screen, player.rect.centerx, player.rect.top - 10, BOLA_R)
        hoop.draw_depan(screen)
        draw_text(screen, str(score), 36, WIDTH // 2, 8)
        for i in range(nyawa):
            gambar_bola(screen, WIDTH - 24 - i * 30, 24, 11)
        if lama_pesan > 0:
            draw_text(screen, pesan, 40, WIDTH // 2, HEIGHT // 2, YELLOW)
    pygame.display.flip()

pygame.quit()
