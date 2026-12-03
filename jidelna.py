import math
import random
import sys
import traceback
import pygame

try:
    pygame.init()
    pygame.joystick.init()

    controller = None
    if pygame.joystick.get_count() > 0:
        controller = pygame.joystick.Joystick(0)
        controller.init()
        print(f"Připojen ovladač: {controller.get_name()}")

    SIRKA, VYSKA = 1040, 740
    OKNO = pygame.display.set_mode((SIRKA, VYSKA))
    pygame.display.set_caption("Školní Jídelna Tycoon 2D")
    FPS = 60

    # Barevná paleta
    BILA = (255, 255, 255)
    CERNA = (20, 24, 32)
    STIN = (155, 146, 130)
    STIN_KUCHYNE = (145, 162, 182)

    JIDELNA_PODLAHA = (239, 232, 217)
    JIDELNA_DLAZDICE = (227, 218, 200)
    OKNO_NEBE = (165, 214, 245)
    OKNO_RAM = (128, 86, 48)

    KUCHYNE_STENA = (204, 219, 236)
    KUCHYNE_OBKLAD = (188, 206, 226)
    KUCHYNE_PODLAHA = (176, 184, 196)

    PULT_SPOD = (96, 58, 28)
    PULT_DESKA = (176, 118, 64)
    PULT_LESK = (208, 154, 98)

    ZELENA = (42, 138, 84)
    ZELENA_SVIT = (68, 188, 118)
    CERVENA = (208, 76, 76)
    ZLUTA = (245, 204, 54)
    MODRA = (62, 124, 188)
    MODRA_SVIT = (96, 158, 224)
    FIALOVA = (124, 82, 186)
    FIALOVA_SVIT = (154, 112, 216)
    ORANZOVA = (232, 120, 36)
    ORANZOVA_SVIT = (248, 146, 56)
    KOS_BARVA = (102, 106, 118)
    VYZNACENI = (255, 218, 45)

    try:
        FONT_VELKY = pygame.font.SysFont("arial", 24, bold=True)
        FONT_STREDNI = pygame.font.SysFont("arial", 17, bold=True)
        FONT_MALY = pygame.font.SysFont("arial", 14, bold=True)
        FONT_POPIS = pygame.font.SysFont("arial", 13)
    except Exception:
        FONT_VELKY = pygame.font.Font(None, 30)
        FONT_STREDNI = pygame.font.Font(None, 22)
        FONT_MALY = pygame.font.Font(None, 18)
        FONT_POPIS = pygame.font.Font(None, 17)

    JIDLA = {
        "RIZEK": {
            "nazev": "Řízek s bramborem",
            "tisk": "Řízek",
            "zkratka": "ŘÍZ",
            "klavesa_popis": "[1 / +]",
            "cas": 2.4,
            "zaklad_cena": 55,
            "suroviny": 1,
            "barva": (214, 158, 74),
            "doplnek": (245, 222, 145),
        },
        "RAJSKA": {
            "nazev": "Rajská s těstovinami",
            "tisk": "Rajská",
            "zkratka": "RAJ",
            "klavesa_popis": "[2 / ě]",
            "cas": 2.0,
            "zaklad_cena": 45,
            "suroviny": 1,
            "barva": (212, 72, 62),
            "doplnek": (248, 228, 150),
        },
        "KNEDLIKY": {
            "nazev": "Knedlíky s vajíčkem",
            "tisk": "Knedlíky",
            "zkratka": "KNE",
            "klavesa_popis": "[3 / š]",
            "cas": 3.2,
            "zaklad_cena": 65,
            "suroviny": 2,
            "barva": (235, 215, 120),
            "doplnek": (245, 165, 45),
        },
    }

    def kresli_jidlo_ikona(surface, cx, cy, typ_jidla, polomer=15):
        ix, iy = int(cx), int(cy)
        info = JIDLA[typ_jidla]
        # Talíř se stínem
        pygame.draw.circle(surface, (140, 145, 155), (ix + 2, iy + 3), polomer + 3)
        pygame.draw.circle(surface, (245, 247, 250), (ix, iy), polomer + 3)
        pygame.draw.circle(surface, (205, 210, 218), (ix, iy), polomer + 3, 2)
        pygame.draw.circle(surface, CERNA, (ix, iy), polomer + 3, 1)

        if typ_jidla == "RIZEK":
            # Křupavý řízek + brambor + citron
            pygame.draw.ellipse(surface, info["barva"], (ix - polomer + 2, iy - polomer + 4, polomer * 2 - 4, polomer * 2 - 8))
            pygame.draw.ellipse(surface, (165, 112, 42), (ix - polomer + 2, iy - polomer + 4, polomer * 2 - 4, polomer * 2 - 8), 2)
            pygame.draw.circle(surface, info["doplnek"], (ix + polomer // 2, iy + polomer // 3), max(3, polomer // 3))
            pygame.draw.circle(surface, (250, 225, 65), (ix - polomer // 2, iy - polomer // 3), max(2, polomer // 4))
        elif typ_jidla == "RAJSKA":
            # Rajská omáčka + těstoviny + lístek
            pygame.draw.circle(surface, info["barva"], (ix, iy), polomer - 1)
            pygame.draw.circle(surface, (232, 96, 82), (ix - 2, iy - 2), max(2, polomer // 2))
            pygame.draw.rect(surface, info["doplnek"], (ix - 4, iy - 3, 8, 5), border_radius=2)
            pygame.draw.rect(surface, info["doplnek"], (ix + 1, iy + 2, 7, 5), border_radius=2)
            pygame.draw.circle(surface, (68, 168, 86), (ix + polomer // 2, iy - polomer // 2), max(2, polomer // 4))
        else:
            # Knedlíky + vajíčko + pažitka
            pygame.draw.circle(surface, info["barva"], (ix - polomer // 3, iy + 2), max(4, polomer // 2))
            pygame.draw.circle(surface, info["barva"], (ix + polomer // 3, iy + 2), max(4, polomer // 2))
            pygame.draw.circle(surface, (252, 248, 232), (ix, iy - polomer // 3), max(4, polomer // 2))
            pygame.draw.circle(surface, info["doplnek"], (ix, iy - polomer // 3), max(2, polomer // 4))
            pygame.draw.circle(surface, (72, 172, 82), (ix - 2, iy - 1), max(2, polomer // 6))

    class Castice:
        def __init__(self, x, y, barva):
            self.x = x
            self.y = y
            kat = random.uniform(0, math.tau)
            rych = random.uniform(35, 115)
            self.vx = math.cos(kat) * rych
            self.vy = math.sin(kat) * rych - 25
            self.zivot = random.uniform(0.35, 0.7)
            self.max_zivot = self.zivot
            self.barva = barva
            self.velikost = random.randint(3, 6)

        def update(self, dt):
            self.zivot -= dt
            self.x += self.vx * dt
            self.y += self.vy * dt
            self.vy += 160 * dt

        def draw(self, surface):
            if self.zivot > 0:
                r = max(1, int(self.velikost * (self.zivot / self.max_zivot)))
                pygame.draw.circle(surface, self.barva, (int(self.x), int(self.y)), r)

    class Kuchar:
        def __init__(self, x, y):
            self.x = x
            self.y = y
            self.polomer = 22
            self.rychlost = 330
            self.drzi_jidlo = None
            self.krok_cas = 0.0
            self.hybe_se = False

        def update(self, keys, dt):
            dx, dy = 0.0, 0.0
            if keys[pygame.K_w]:
                dy -= 1.0
            if keys[pygame.K_s]:
                dy += 1.0
            if keys[pygame.K_a]:
                dx -= 1.0
            if keys[pygame.K_d]:
                dx += 1.0

            if controller:
                try:
                    j_x = controller.get_axis(0)
                    j_y = controller.get_axis(1)
                    if abs(j_x) > 0.2:
                        dx += j_x
                    if abs(j_y) > 0.2:
                        dy += j_y
                except Exception:
                    pass

            if dx != 0.0 and dy != 0.0:
                length = (dx**2 + dy**2) ** 0.5
                dx /= length
                dy /= length

            self.hybe_se = (abs(dx) > 0.05 or abs(dy) > 0.05)
            if self.hybe_se:
                self.krok_cas += dt * 11.0
            else:
                self.krok_cas = 0.0

            self.x += dx * self.rychlost * dt
            self.y += dy * self.rychlost * dt

            self.x = max(self.polomer + 14, min(SIRKA - self.polomer - 14, self.x))
            self.y = max(118 + self.polomer, min(472 - self.polomer, self.y))

        def draw(self, surface):
            poskok = abs(math.sin(self.krok_cas)) * 4.0 if self.hybe_se else 0.0
            kx, ky = int(self.x), int(self.y - poskok)

            # Stín
            pygame.draw.ellipse(surface, STIN, (int(self.x) - 20, int(self.y) + 14, 40, 13))
            # Nohy / boty
            noha_pos = math.sin(self.krok_cas) * 5.0 if self.hybe_se else 0.0
            pygame.draw.circle(surface, CERNA, (int(self.x) - 8, int(self.y + 15 + noha_pos)), 6)
            pygame.draw.circle(surface, CERNA, (int(self.x) + 8, int(self.y + 15 - noha_pos)), 6)

            # Tělo + zástěra
            pygame.draw.circle(surface, (236, 102, 156), (kx, ky), self.polomer)
            pygame.draw.rect(surface, (250, 252, 255), (kx - 13, ky - 4, 26, 20), border_radius=5)
            pygame.draw.line(surface, (236, 102, 156), (kx, ky - 4), (kx, ky + 16), 2)
            pygame.draw.circle(surface, CERNA, (kx, ky), self.polomer, 2)

            # Hlava a obličej
            pygame.draw.circle(surface, (255, 222, 190), (kx, ky - 22), 12)
            pygame.draw.circle(surface, (65, 45, 32), (kx - 4, ky - 23), 2)
            pygame.draw.circle(surface, (65, 45, 32), (kx + 4, ky - 23), 2)
            pygame.draw.arc(surface, (165, 65, 75), (kx - 4, ky - 21, 8, 6), 3.4, 6.1, 2)
            pygame.draw.circle(surface, CERNA, (kx, ky - 22), 12, 2)

            # Kuchařská čepice
            pygame.draw.rect(surface, BILA, (kx - 13, ky - 40, 26, 13), border_radius=4)
            pygame.draw.circle(surface, BILA, (kx - 8, ky - 43), 7)
            pygame.draw.circle(surface, BILA, (kx, ky - 45), 8)
            pygame.draw.circle(surface, BILA, (kx + 8, ky - 43), 7)
            pygame.draw.rect(surface, CERNA, (kx - 13, ky - 40, 26, 13), 2, border_radius=4)

            if self.drzi_jidlo:
                kresli_jidlo_ikona(surface, kx, ky - 62, self.drzi_jidlo, 13)

    class Pomocnik:
        def __init__(self, x, y):
            self.x = x
            self.y = y
            self.cas = 0.0

        def update(self, dt, hra):
            self.cas += dt * 4.0
            if hra.pocet_pomocniku <= 0:
                return
            for sporak in hra.sporaky:
                if sporak.vari_se and not sporak.hotovo:
                    sporak.cas_vareni += dt * (0.28 * hra.pocet_pomocniku)
                    if sporak.cas_vareni >= sporak.celkovy_cas:
                        sporak.hotovo = True

        def draw(self, surface, pocet):
            if pocet <= 0:
                return
            for i in range(pocet):
                px = self.x + i * 62
                py = int(self.y + math.sin(self.cas + i) * 2.5)
                pygame.draw.ellipse(surface, STIN_KUCHYNE, (px - 17, py + 12, 34, 11))
                pygame.draw.circle(surface, (84, 174, 218), (px, py), 17)
                pygame.draw.rect(surface, (242, 246, 250), (px - 10, py - 2, 20, 15), border_radius=4)
                pygame.draw.circle(surface, CERNA, (px, py), 17, 2)

                pygame.draw.circle(surface, (255, 222, 190), (px, py - 18), 9)
                pygame.draw.circle(surface, (55, 45, 40), (px - 3, py - 19), 1)
                pygame.draw.circle(surface, (55, 45, 40), (px + 3, py - 19), 1)
                pygame.draw.circle(surface, CERNA, (px, py - 18), 9, 2)

                pygame.draw.rect(surface, BILA, (px - 10, py - 30, 20, 8), border_radius=3)
                pygame.draw.rect(surface, CERNA, (px - 10, py - 30, 20, 8), 2, border_radius=3)

                txt = FONT_MALY.render("P", True, CERNA)
                surface.blit(txt, (px - txt.get_width() // 2, py - 8))

    class Student:
        def __init__(self, x, y, pozadovane_jidlo, max_trp=30.0, ubytek_koef=1.0):
            self.x = x
            self.y = y
            self.cil_x = x
            self.jidlo = pozadovane_jidlo
            self.max_trpelivost = max_trp
            self.trpelivost = self.max_trpelivost
            self.ubytek_koef = ubytek_koef
            self.barva = (random.randint(65, 185), random.randint(110, 225), random.randint(155, 255))
            self.batoh_barva = random.choice([(132, 86, 48), (68, 118, 178), (186, 84, 72), (76, 152, 98)])
            self.vlasy_barva = random.choice([(62, 42, 28), (195, 152, 72), (35, 35, 42), (138, 68, 42)])
            self.krok_cas = random.uniform(0, 6)

        def update(self, dt):
            if self.x > self.cil_x:
                self.x -= 205 * dt
                self.krok_cas += dt * 12.0
                if self.x < self.cil_x:
                    self.x = self.cil_x
            else:
                self.krok_cas += dt * 2.5
            self.trpelivost -= dt * self.ubytek_koef

        def draw(self, surface):
            pomer = max(0.0, self.trpelivost / self.max_trpelivost)
            poskok = abs(math.sin(self.krok_cas)) * (3.0 if self.x > self.cil_x else 1.2)
            sx, sy = int(self.x), int(self.y - poskok)

            # Stín
            pygame.draw.ellipse(surface, STIN, (int(self.x) - 18, int(self.y) + 13, 36, 11))

            # Batoh
            pygame.draw.rect(surface, self.batoh_barva, (sx + 10, sy - 11, 11, 22), border_radius=5)
            pygame.draw.line(surface, (235, 225, 205), (sx + 12, sy - 4), (sx + 19, sy - 4), 2)
            pygame.draw.rect(surface, CERNA, (sx + 10, sy - 11, 11, 22), 2, border_radius=5)

            # Tělo
            pygame.draw.circle(surface, self.barva, (sx, sy), 19)
            pygame.draw.circle(surface, CERNA, (sx, sy), 19, 2)

            # Hlava + vlasy + výraz
            pygame.draw.circle(surface, (255, 220, 185), (sx, sy - 21), 12)
            pygame.draw.arc(surface, self.vlasy_barva, (sx - 12, sy - 33, 24, 16), 0.1, 3.05, 5)
            pygame.draw.circle(surface, (50, 42, 38), (sx - 4, sy - 22), 2)
            pygame.draw.circle(surface, (50, 42, 38), (sx + 4, sy - 22), 2)
            if pomer > 0.35:
                pygame.draw.arc(surface, (145, 58, 58), (sx - 4, sy - 20, 8, 5), 3.4, 6.1, 2)
            else:
                pygame.draw.arc(surface, (175, 45, 45), (sx - 4, sy - 15, 8, 5), 0.3, 2.8, 2)
            pygame.draw.circle(surface, CERNA, (sx, sy - 21), 12, 2)

            # Bublina s objednávkou
            bublina_rect = pygame.Rect(sx - 35, sy - 80, 70, 36)
            pygame.draw.rect(surface, (175, 168, 152), bublina_rect.move(2, 2), border_radius=9)
            pygame.draw.rect(surface, BILA, bublina_rect, border_radius=9)
            pygame.draw.rect(surface, CERNA, bublina_rect, 2, border_radius=9)

            kresli_jidlo_ikona(surface, sx - 15, sy - 62, self.jidlo, 9)
            text = FONT_MALY.render(JIDLA[self.jidlo]["zkratka"], True, CERNA)
            surface.blit(text, (sx - 1, sy - 70))

            # Ukazatel trpělivosti
            barva_trp = ZELENA if pomer > 0.5 else (ZLUTA if pomer > 0.25 else CERVENA)
            pygame.draw.rect(surface, CERNA, (sx - 24, int(self.y) + 25, 48, 8), border_radius=4)
            pygame.draw.rect(surface, barva_trp, (sx - 23, int(self.y) + 26, int(46 * pomer), 6), border_radius=3)

    class Sporak:
        def __init__(self, x, y, index):
            self.rect = pygame.Rect(x, y, 116, 94)
            self.index = index
            self.vari_se = None
            self.cas_vareni = 0.0
            self.celkovy_cas = 0.0
            self.hotovo = False

        def zacit_varit(self, typ_jidla, rychlost_koef):
            if self.vari_se is None:
                self.vari_se = typ_jidla
                self.celkovy_cas = JIDLA[typ_jidla]["cas"] / rychlost_koef
                self.cas_vareni = 0.0
                self.hotovo = False
                return True
            return False

        def update(self, dt):
            if self.vari_se and not self.hotovo:
                self.cas_vareni += dt
                if self.cas_vareni >= self.celkovy_cas:
                    self.hotovo = True

        def draw(self, surface):
            # Stín + tělo sporáku
            pygame.draw.rect(surface, STIN_KUCHYNE, (self.rect.x + 3, self.rect.y + 5, self.rect.width, self.rect.height), border_radius=9)
            pygame.draw.rect(surface, (92, 98, 110), self.rect, border_radius=9)
            pygame.draw.rect(surface, (124, 130, 142), (self.rect.x + 4, self.rect.y + 4, self.rect.width - 8, 22), border_radius=6)
            pygame.draw.rect(surface, CERNA, self.rect, 3, border_radius=9)

            # Knoflíky sporáku
            for gx in (self.rect.x + 22, self.rect.right - 22):
                pygame.draw.circle(surface, (210, 215, 225), (gx, self.rect.y + 15), 5)
                pygame.draw.circle(surface, CERNA, (gx, self.rect.y + 15), 5, 1)

            # Plotýnka
            plotynka_barva = ORANZOVA if (self.vari_se and not self.hotovo) else (32, 36, 44)
            pygame.draw.circle(surface, plotynka_barva, (self.rect.centerx, self.rect.centery + 4), 24)
            pygame.draw.circle(surface, (145, 152, 164), (self.rect.centerx, self.rect.centery + 4), 24, 2)
            pygame.draw.circle(surface, CERNA, (self.rect.centerx, self.rect.centery + 4), 24, 2)

            if self.vari_se:
                kresli_jidlo_ikona(surface, self.rect.centerx, self.rect.centery + 4, self.vari_se, 15)

                pomer = min(1.0, self.cas_vareni / self.celkovy_cas)
                pygame.draw.rect(surface, CERNA, (self.rect.x + 12, self.rect.bottom - 20, 92, 10), border_radius=4)
                barva_bar = ZELENA_SVIT if self.hotovo else ZLUTA
                pygame.draw.rect(surface, barva_bar, (self.rect.x + 13, self.rect.bottom - 19, int(90 * pomer), 8), border_radius=3)

                if self.hotovo:
                    txt = FONT_MALY.render("HOTOVO!", True, ZELENA_SVIT)
                    surface.blit(txt, (self.rect.centerx - txt.get_width() // 2, self.rect.y + 7))
            else:
                txt = FONT_MALY.render(f"Sporák {self.index + 1}", True, BILA)
                surface.blit(txt, (self.rect.centerx - txt.get_width() // 2, self.rect.y + 8))

    class OdpadkovyKos:
        def __init__(self, x, y):
            self.rect = pygame.Rect(x, y, 64, 76)

        def draw(self, surface):
            pygame.draw.rect(surface, STIN_KUCHYNE, (self.rect.x + 3, self.rect.y + 4, self.rect.width, self.rect.height), border_radius=7)
            pygame.draw.rect(surface, KOS_BARVA, self.rect, border_radius=7)
            for lx in (16, 32, 48):
                pygame.draw.line(surface, (78, 82, 94), (self.rect.x + lx, self.rect.y + 12), (self.rect.x + lx, self.rect.bottom - 8), 2)
            pygame.draw.rect(surface, CERNA, self.rect, 2, border_radius=7)
            pygame.draw.rect(surface, (82, 86, 98), (self.rect.x - 4, self.rect.y - 6, 72, 11), border_radius=4)
            pygame.draw.rect(surface, CERNA, (self.rect.x - 4, self.rect.y - 6, 72, 11), 2, border_radius=4)

            txt = FONT_MALY.render("KOŠ [E/B]", True, BILA)
            surface.blit(txt, (self.rect.centerx - txt.get_width() // 2, self.rect.centery - 8))

    class Hra:
        def __init__(self):
            self.penize = 320
            self.reputace = 100
            self.den = 1
            self.cas_dne = 0.0
            self.delka_dne = 36.0
            self.obslouzeno_celkem = 0
            self.obslouzeno_dnes = 0
            self.trzby_dnes = 0

            self.vlna = 1
            self.cas_vlny = 0.0
            self.delka_vlny = 12.0
            self.banner_vlny_timer = 2.5

            self.suroviny = 12
            self.cena_baleni_surovin = 65
            self.rychlost_vareni = 1.0
            self.cena_upgrade_rychlost = 140
            self.cena_novy_sporak = 220
            self.uroven_kvality = 1
            self.cena_upgrade_kvalita = 180
            self.pocet_pomocniku = 0
            self.cena_pomocnik = 260

            self.kuchar = Kuchar(260, 365)
            self.pomocnik = Pomocnik(565, 168)
            self.sporaky = [Sporak(70, 128, 0), Sporak(198, 128, 1)]
            self.kos = OdpadkovyKos(SIRKA - 86, 134)
            self.studenti = []
            self.castice = []

            self.vybrane_menu_idx = 0
            self.spawn_timer = 0.0
            self.zprava = "WASD = pohyb | 1/+, 2/ě, 3/š = vaření | Z/X nebo D-Pad + Mezerník = menu bez myši"
            self.zprava_timer = 7.5
            self.shrnuti_dne = None
            self.shrnuti_timer = 0.0

        def pridej_castice(self, x, y, barva, pocet=12):
            for _ in range(pocet):
                self.castice.append(Castice(x, y, barva))

        def aktualni_interval_spawnu(self):
            rychlost_vlny = (self.vlna - 1) * 0.32 + (self.den - 1) * 0.25
            return max(1.05, 4.0 - rychlost_vlny)

        def aktualni_ubytek_trpelivosti(self):
            return min(2.2, 1.0 + (self.vlna - 1) * 0.14 + (self.den - 1) * 0.08)

        def zahajit_dalsi_vlnu(self):
            self.vlna += 1
            self.cas_vlny = 0.0
            self.banner_vlny_timer = 2.6
            self.nastav_zpravu(f"Vlna {self.vlna}! Studenti chodí častěji a jsou netrpělivější.")

        def cena_jidla(self, typ_jidla):
            return int(JIDLA[typ_jidla]["zaklad_cena"] * (1.0 + (self.uroven_kvality - 1) * 0.25))

        def nastav_zpravu(self, text):
            self.zprava = text
            self.zprava_timer = 3.5

        def spawn_student(self):
            if len(self.studenti) < 6:
                vyber = random.choice(list(JIDLA.keys()))
                max_trp = max(16.0, 31.0 - (self.den - 1) * 1.2 - (self.vlna - 1) * 0.8)
                novy_student = Student(SIRKA + 40, 415, vyber, max_trp, self.aktualni_ubytek_trpelivosti())
                self.studenti.append(novy_student)
                self.prepocti_frontu()

        def prepocti_frontu(self):
            for i, student in enumerate(self.studenti):
                student.cil_x = 270 + i * 102

        def var_jidlo(self, typ_jidla):
            potreba_sur = JIDLA[typ_jidla]["suroviny"]
            if self.suroviny < potreba_sur:
                self.nastav_zpravu("Docházejí suroviny! Stiskni [4] pro dokoupení.")
                return

            for sporak in self.sporaky:
                if sporak.vari_se is None:
                    self.suroviny -= potreba_sur
                    sporak.zacit_varit(typ_jidla, self.rychlost_vareni)
                    self.pridej_castice(sporak.rect.centerx, sporak.rect.centery, ZLUTA, 8)
                    self.nastav_zpravu(f"Vaří se: {JIDLA[typ_jidla]['nazev']} (-{potreba_sur} sur.)")
                    return
            self.nastav_zpravu("Všechny sporáky jsou obsazené!")

        def koupit_suroviny(self):
            if self.penize >= self.cena_baleni_surovin:
                self.penize -= self.cena_baleni_surovin
                self.suroviny += 10
                self.nastav_zpravu("Naskladněno +10 surovin!")
            else:
                self.nastav_zpravu("Nedostatek peněz na suroviny!")

        def koupit_sporak(self):
            if len(self.sporaky) >= 4:
                self.nastav_zpravu("Máš maximum sporáků (4)!")
                return
            if self.penize >= self.cena_novy_sporak:
                self.penize -= self.cena_novy_sporak
                idx = len(self.sporaky)
                self.sporaky.append(Sporak(70 + idx * 128, 128, idx))
                self.cena_novy_sporak = int(self.cena_novy_sporak * 1.55)
                self.nastav_zpravu("Přibyl nový sporák!")
            else:
                self.nastav_zpravu("Nedostatek peněz na nový sporák!")

        def vylepsit_rychlost(self):
            if self.penize >= self.cena_upgrade_rychlost:
                self.penize -= self.cena_upgrade_rychlost
                self.rychlost_vareni += 0.25
                self.cena_upgrade_rychlost = int(self.cena_upgrade_rychlost * 1.45)
                self.nastav_zpravu("Vaření zrychleno!")
            else:
                self.nastav_zpravu("Nedostatek peněz na vylepšení rychlosti!")

        def vylepsit_kvalitu_nebo_pomocnika(self):
            if self.uroven_kvality < 3:
                if self.penize >= self.cena_upgrade_kvalita:
                    self.penize -= self.cena_upgrade_kvalita
                    self.uroven_kvality += 1
                    self.cena_upgrade_kvalita = int(self.cena_upgrade_kvalita * 1.6)
                    self.nastav_zpravu(f"Kvalita jídel zvýšena na úroveň {self.uroven_kvality}!")
                else:
                    self.nastav_zpravu("Nedostatek peněz na zvýšení kvality!")
            elif self.pocet_pomocniku < 2:
                if self.penize >= self.cena_pomocnik:
                    self.penize -= self.cena_pomocnik
                    self.pocet_pomocniku += 1
                    self.cena_pomocnik = int(self.cena_pomocnik * 1.6)
                    self.nastav_zpravu("Najat nový pomocník do kuchyně!")
                else:
                    self.nastav_zpravu("Nedostatek peněz na pomocníka!")
            else:
                self.nastav_zpravu("Kvalita i tým pomocníků jsou na maximu!")

        def vyhodit_jidlo(self):
            if self.kuchar.drzi_jidlo:
                self.pridej_castice(self.kos.rect.centerx, self.kos.rect.centery, (150, 155, 165), 10)
                self.kuchar.drzi_jidlo = None
                self.nastav_zpravu("Jídlo vyhozeno do koše.")

        def provest_akci_vyberu(self):
            klice = list(JIDLA.keys())
            if self.vybrane_menu_idx < len(klice):
                self.var_jidlo(klice[self.vybrane_menu_idx])
            elif self.vybrane_menu_idx == 3:
                self.koupit_suroviny()
            elif self.vybrane_menu_idx == 4:
                self.koupit_sporak()
            elif self.vybrane_menu_idx == 5:
                self.vylepsit_rychlost()
            elif self.vybrane_menu_idx == 6:
                self.vylepsit_kvalitu_nebo_pomocnika()

        def ukoncit_den(self):
            rezie = 45 + self.den * 20 + len(self.sporaky) * 10 + self.pocet_pomocniku * 25
            cisty_zisk_dne = self.trzby_dnes - rezie
            self.penize -= rezie
            self.shrnuti_dne = (
                f"Konec dne {self.den} (vlna {self.vlna}): Obslouženo {self.obslouzeno_dnes} | "
                f"Tržby {self.trzby_dnes} Kč | Režie -{rezie} Kč | Bilance {cisty_zisk_dne:+d} Kč"
            )
            self.shrnuti_timer = 5.5

            if self.penize < 0:
                self.reputace = 0
                self.nastav_zpravu("Jídelna zbankrotovala! Nedokázal jsi pokrýt provozní náklady.")
                return

            self.den += 1
            self.cas_dne = 0.0
            self.obslouzeno_dnes = 0
            self.trzby_dnes = 0
            self.zahajit_dalsi_vlnu()

        def update(self, dt, keys):
            for c in self.castice[:]:
                c.update(dt)
                if c.zivot <= 0:
                    self.castice.remove(c)

            if self.reputace <= 0:
                return

            if self.zprava_timer > 0:
                self.zprava_timer -= dt
            if self.shrnuti_timer > 0:
                self.shrnuti_timer -= dt
                if self.shrnuti_timer <= 0:
                    self.shrnuti_dne = None
            if self.banner_vlny_timer > 0:
                self.banner_vlny_timer -= dt

            self.cas_dne += dt
            if self.cas_dne >= self.delka_dne:
                self.ukoncit_den()
                if self.reputace <= 0:
                    return

            self.cas_vlny += dt
            if self.cas_vlny >= self.delka_vlny:
                self.zahajit_dalsi_vlnu()

            self.kuchar.update(keys, dt)
            self.pomocnik.update(dt, self)

            self.spawn_timer += dt
            if self.spawn_timer >= self.aktualni_interval_spawnu():
                self.spawn_timer = 0.0
                self.spawn_student()

            for sporak in self.sporaky:
                sporak.update(dt)

            for student in self.studenti[:]:
                student.update(dt)
                if student.trpelivost <= 0:
                    self.pridej_castice(student.x, student.y, CERVENA, 12)
                    self.studenti.remove(student)
                    self.reputace = max(0, self.reputace - 15)
                    self.prepocti_frontu()
                    self.nastav_zpravu("Student odešel naštvaný! Reputace -15 %")

            for sporak in self.sporaky:
                if sporak.hotovo and self.kuchar.drzi_jidlo is None:
                    vzd = ((self.kuchar.x - sporak.rect.centerx) ** 2 + (self.kuchar.y - sporak.rect.centery) ** 2) ** 0.5
                    if vzd < 55:
                        self.kuchar.drzi_jidlo = sporak.vari_se
                        sporak.vari_se = None
                        sporak.hotovo = False
                        sporak.cas_vareni = 0.0
                        self.pridej_castice(self.kuchar.x, self.kuchar.y - 30, ZELENA_SVIT, 8)
                        self.nastav_zpravu(f"Vzato na tác: {JIDLA[self.kuchar.drzi_jidlo]['nazev']}")

            kos_vzd = ((self.kuchar.x - self.kos.rect.centerx) ** 2 + (self.kuchar.y - self.kos.rect.centery) ** 2) ** 0.5
            if kos_vzd < 55 and self.kuchar.drzi_jidlo:
                b_pressed = False
                if controller:
                    try:
                        b_pressed = controller.get_button(1)
                    except Exception:
                        pass
                if keys[pygame.K_e] or b_pressed:
                    self.vyhodit_jidlo()

            if self.kuchar.drzi_jidlo and self.studenti:
                prvni_student = self.studenti[0]
                vzd = ((self.kuchar.x - prvni_student.x) ** 2 + (self.kuchar.y - prvni_student.y) ** 2) ** 0.5
                if vzd < 55:
                    if prvni_student.jidlo == self.kuchar.drzi_jidlo:
                        cena = self.cena_jidla(self.kuchar.drzi_jidlo)
                        bonus_koef = 12 + (self.uroven_kvality - 1) * 4
                        bonus = int((prvni_student.trpelivost / prvni_student.max_trpelivost) * bonus_koef)
                        celkem = cena + bonus

                        self.penize += celkem
                        self.trzby_dnes += celkem
                        self.reputace = min(100, self.reputace + 2)
                        self.obslouzeno_celkem += 1
                        self.obslouzeno_dnes += 1
                        self.pridej_castice(prvni_student.x, prvni_student.y - 10, ZLUTA, 14)

                        self.nastav_zpravu(f"Doručeno! +{celkem} Kč (včetně spropitného {bonus} Kč)")
                        self.kuchar.drzi_jidlo = None
                        self.studenti.pop(0)
                        self.prepocti_frontu()
                    else:
                        self.nastav_zpravu("Špatné jídlo pro prvního studenta! Odnes do koše [E/B].")

        def draw(self, surface):
            surface.fill(JIDELNA_PODLAHA)

            # Dlaždice jídelny
            dlazdice = 52
            for gx in range(0, SIRKA, dlazdice):
                for gy in range(327, 495, dlazdice):
                    if ((gx // dlazdice) + (gy // dlazdice)) % 2 == 0:
                        pygame.draw.rect(surface, JIDELNA_DLAZDICE, (gx, gy, dlazdice, dlazdice))

            # Školní jídelní stoly a židle v dolní části místnosti
            for st_x in (90, 440, 790):
                st_rect = pygame.Rect(st_x, 456, 130, 28)
                pygame.draw.rect(surface, STIN, st_rect.move(2, 3), border_radius=5)
                pygame.draw.rect(surface, PULT_DESKA, st_rect, border_radius=5)
                pygame.draw.rect(surface, CERNA, st_rect, 2, border_radius=5)
                for zx in (st_x + 18, st_x + 92):
                    pygame.draw.rect(surface, PULT_SPOD, (zx, 448, 20, 8), border_radius=3)

            # Kuchyně a obklady
            pygame.draw.rect(surface, KUCHYNE_STENA, (0, 62, SIRKA, 218))
            for gx in range(0, SIRKA, 48):
                for gy in range(62, 278, 48):
                    if ((gx // 48) + (gy // 48)) % 2 == 1:
                        pygame.draw.rect(surface, KUCHYNE_OBKLAD, (gx, gy, 48, 48))

            # Okno v kuchyni
            okno_rect = pygame.Rect(735, 118, 120, 96)
            pygame.draw.rect(surface, OKNO_RAM, okno_rect.inflate(10, 10), border_radius=6)
            pygame.draw.rect(surface, OKNO_NEBE, okno_rect, border_radius=4)
            pygame.draw.circle(surface, (255, 240, 150), (okno_rect.right - 26, okno_rect.top + 24), 13)
            pygame.draw.line(surface, OKNO_RAM, okno_rect.midtop, okno_rect.midbottom, 4)
            pygame.draw.line(surface, OKNO_RAM, okno_rect.midleft, okno_rect.midright, 4)
            pygame.draw.rect(surface, CERNA, okno_rect.inflate(10, 10), 2, border_radius=6)

            pygame.draw.line(surface, (158, 174, 194), (0, 62), (SIRKA, 62), 3)

            # Výdejní pult se dřevem a leskem
            pygame.draw.rect(surface, PULT_SPOD, (0, 291, SIRKA, 36))
            pygame.draw.rect(surface, PULT_DESKA, (0, 280, SIRKA, 12))
            pygame.draw.line(surface, PULT_LESK, (0, 282), (SIRKA, 282), 3)
            for px in range(24, SIRKA, 64):
                pygame.draw.line(surface, (82, 48, 22), (px, 294), (px, 324), 2)
            pygame.draw.rect(surface, CERNA, (0, 280, SIRKA, 47), 3)

            # Horní lišta
            pygame.draw.rect(surface, (20, 24, 32), (0, 0, SIRKA, 62))
            pygame.draw.line(surface, (72, 82, 98), (0, 61), (SIRKA, 61), 2)

            txt_penize = FONT_VELKY.render(f"Pokladna: {self.penize} Kč", True, ZLUTA)
            txt_sur = FONT_STREDNI.render(f"Suroviny: {self.suroviny}", True, (140, 225, 255))
            txt_rep = FONT_STREDNI.render(f"Reputace: {self.reputace}%", True, ZELENA_SVIT if self.reputace > 40 else CERVENA)
            zbyva_sec = max(0, int(self.delka_dne - self.cas_dne))
            txt_den = FONT_STREDNI.render(
                f"Den {self.den} | Vlna {self.vlna} ({zbyva_sec}s) | Lvl.{self.uroven_kvality}",
                True,
                BILA,
            )

            surface.blit(txt_penize, (18, 16))
            surface.blit(txt_sur, (250, 20))
            surface.blit(txt_rep, (405, 20))
            surface.blit(txt_den, (565, 20))

            for sporak in self.sporaky:
                sporak.draw(surface)
            self.kos.draw(surface)
            self.pomocnik.draw(surface, self.pocet_pomocniku)

            for student in self.studenti:
                student.draw(surface)

            self.kuchar.draw(surface)

            for c in self.castice:
                c.draw(surface)

            # Spodní ovládací panel
            pygame.draw.rect(surface, (34, 39, 49), (0, 495, SIRKA, 245))
            pygame.draw.line(surface, CERNA, (0, 495), (SIRKA, 495), 3)

            mys_pos = pygame.mouse.get_pos()
            self.tlacitka_jidla = []
            x_offset = 18

            for idx, (kod, info) in enumerate(JIDLA.items()):
                rect = pygame.Rect(x_offset, 512, 162, 162)
                is_sel = (self.vybrane_menu_idx == idx)
                barva_tl = info["barva"]
                if rect.collidepoint(mys_pos):
                    barva_tl = (min(255, barva_tl[0] + 28), min(255, barva_tl[1] + 28), min(255, barva_tl[2] + 28))

                pygame.draw.rect(surface, (18, 21, 28), rect.move(2, 3), border_radius=10)
                pygame.draw.rect(surface, barva_tl, rect, border_radius=10)
                pygame.draw.rect(surface, VYZNACENI if is_sel else CERNA, rect, 5 if is_sel else 3, border_radius=10)

                cena_akt = self.cena_jidla(kod)
                t1 = FONT_STREDNI.render(info["tisk"], True, CERNA)
                t2 = FONT_POPIS.render(f"Suroviny: {info['suroviny']} ks", True, CERNA)
                t3 = FONT_POPIS.render(f"Cena: {cena_akt} Kč", True, CERNA)
                t4 = FONT_POPIS.render(f"Čas: {info['cas']}s", True, CERNA)
                t5 = FONT_MALY.render(info["klavesa_popis"], True, (22, 26, 34))

                surface.blit(t1, (rect.x + 10, rect.y + 10))
                surface.blit(t2, (rect.x + 10, rect.y + 42))
                surface.blit(t3, (rect.x + 10, rect.y + 65))
                surface.blit(t4, (rect.x + 10, rect.y + 88))
                surface.blit(t5, (rect.x + 10, rect.y + 125))
                kresli_jidlo_ikona(surface, rect.right - 26, rect.y + 132, kod, 12)

                self.tlacitka_jidla.append((rect, kod))
                x_offset += 172

            self.btn_suroviny = pygame.Rect(545, 512, 235, 76)
            self.btn_sporak = pygame.Rect(790, 512, 232, 76)
            self.btn_rychlost = pygame.Rect(545, 598, 235, 76)

            if self.uroven_kvality < 3:
                popis_4 = f"[7] Kvalita Lvl.{self.uroven_kvality+1} ({self.cena_upgrade_kvalita} Kč)"
            elif self.pocet_pomocniku < 2:
                popis_4 = f"[7] + Pomocník ({self.cena_pomocnik} Kč)"
            else:
                popis_4 = "[7] Tým & Kvalita MAX"
            self.btn_kvalita_pomoc = pygame.Rect(790, 598, 232, 76)

            tovarni_tlacitka = [
                (3, self.btn_suroviny, ORANZOVA, ORANZOVA_SVIT, f"[4] +10 Surovin ({self.cena_baleni_surovin} Kč)"),
                (4, self.btn_sporak, MODRA, MODRA_SVIT, f"[5] + Nový sporák ({self.cena_novy_sporak} Kč)"),
                (5, self.btn_rychlost, ZELENA, ZELENA_SVIT, f"[6] Rychlost ({self.cena_upgrade_rychlost} Kč)"),
                (6, self.btn_kvalita_pomoc, FIALOVA, FIALOVA_SVIT, popis_4),
            ]

            for idx_b, rect_b, col_norm, col_hov, label_b in tovarni_tlacitka:
                sel_b = (self.vybrane_menu_idx == idx_b)
                hov_b = rect_b.collidepoint(mys_pos)
                pygame.draw.rect(surface, (18, 21, 28), rect_b.move(2, 3), border_radius=10)
                pygame.draw.rect(surface, col_hov if (sel_b or hov_b) else col_norm, rect_b, border_radius=10)
                pygame.draw.rect(surface, VYZNACENI if sel_b else CERNA, rect_b, 5 if sel_b else 3, border_radius=10)
                txt_b = FONT_MALY.render(label_b, True, BILA)
                surface.blit(txt_b, (rect_b.x + 12, rect_b.centery - 8))

            txt_help = FONT_POPIS.render(
                "WASD / Páčka: Pohyb | 1/+: Řízek | 2/ě: Rajská | 3/š: Knedlíky | 4-7: Obchod | Z/X / D-Pad + Mezerník: Výběr | E/B: Koš",
                True,
                (205, 212, 224),
            )
            surface.blit(txt_help, (18, 695))

            if self.banner_vlny_timer > 0 and not self.shrnuti_dne:
                w_surf = FONT_STREDNI.render(f"VLNA {self.vlna} — Tempo studentů se zrychluje!", True, ZLUTA)
                w_rect = pygame.Rect(SIRKA // 2 - w_surf.get_width() // 2 - 18, 72, w_surf.get_width() + 36, 32)
                pygame.draw.rect(surface, (28, 35, 52), w_rect, border_radius=6)
                pygame.draw.rect(surface, ZLUTA, w_rect, 2, border_radius=6)
                surface.blit(w_surf, (SIRKA // 2 - w_surf.get_width() // 2, 77))

            if self.zprava_timer > 0:
                msg_surf = FONT_STREDNI.render(self.zprava, True, CERNA)
                bg_rect = pygame.Rect(SIRKA // 2 - msg_surf.get_width() // 2 - 15, 456, msg_surf.get_width() + 30, 30)
                pygame.draw.rect(surface, (255, 255, 220), bg_rect, border_radius=6)
                pygame.draw.rect(surface, CERNA, bg_rect, 2, border_radius=6)
                surface.blit(msg_surf, (SIRKA // 2 - msg_surf.get_width() // 2, 460))

            if self.shrnuti_dne and self.shrnuti_timer > 0:
                sum_surf = FONT_STREDNI.render(self.shrnuti_dne, True, BILA)
                sum_rect = pygame.Rect(SIRKA // 2 - sum_surf.get_width() // 2 - 18, 72, sum_surf.get_width() + 36, 32)
                pygame.draw.rect(surface, (35, 45, 65), sum_rect, border_radius=6)
                pygame.draw.rect(surface, ZLUTA, sum_rect, 2, border_radius=6)
                surface.blit(sum_surf, (SIRKA // 2 - sum_surf.get_width() // 2, 77))

            if self.reputace <= 0:
                overlay = pygame.Surface((SIRKA, VYSKA), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 205))
                surface.blit(overlay, (0, 0))

                go_txt = FONT_VELKY.render("KONEC HRY! Jídelna skončila.", True, CERVENA)
                skore_txt = FONT_STREDNI.render(
                    f"Dosažený den: {self.den} (vlna {self.vlna}) | Obslouženo celkem: {self.obslouzeno_celkem} | Pokladna: {self.penize} Kč",
                    True,
                    BILA,
                )
                restart_txt = FONT_MALY.render("Stiskni [R] nebo [Tlačítko na ovladači] pro novou hru, [ESC] pro konec.", True, ZLUTA)

                surface.blit(go_txt, (SIRKA // 2 - go_txt.get_width() // 2, VYSKA // 2 - 55))
                surface.blit(skore_txt, (SIRKA // 2 - skore_txt.get_width() // 2, VYSKA // 2 - 5))
                surface.blit(restart_txt, (SIRKA // 2 - restart_txt.get_width() // 2, VYSKA // 2 + 45))

    def main():
        clock = pygame.time.Clock()
        hra = Hra()
        hra.spawn_student()

        bezi = True
        dpad_cooldown = 0.0
        pocet_voleb = 7

        while bezi:
            dt = clock.tick(FPS) / 1000.0
            keys = pygame.key.get_pressed()

            if dpad_cooldown > 0:
                dpad_cooldown -= dt

            if controller:
                try:
                    hats = controller.get_hat(0) if controller.get_numhats() > 0 else (0, 0)
                    if dpad_cooldown <= 0:
                        if hats[0] == 1:
                            hra.vybrane_menu_idx = (hra.vybrane_menu_idx + 1) % pocet_voleb
                            dpad_cooldown = 0.18
                        elif hats[0] == -1:
                            hra.vybrane_menu_idx = (hra.vybrane_menu_idx - 1) % pocet_voleb
                            dpad_cooldown = 0.18
                except Exception:
                    pass

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    bezi = False

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        bezi = False
                    if event.key == pygame.K_r and hra.reputace <= 0:
                        hra = Hra()
                        hra.spawn_student()

                    if hra.reputace > 0:
                        znak = (event.unicode or "").lower()

                        if event.key in (pygame.K_1, pygame.K_KP1, pygame.K_PLUS, pygame.K_KP_PLUS) or znak == "+":
                            hra.vybrane_menu_idx = 0
                            hra.var_jidlo("RIZEK")
                        elif event.key in (pygame.K_2, pygame.K_KP2) or znak == "ě":
                            hra.vybrane_menu_idx = 1
                            hra.var_jidlo("RAJSKA")
                        elif event.key in (pygame.K_3, pygame.K_KP3) or znak == "š":
                            hra.vybrane_menu_idx = 2
                            hra.var_jidlo("KNEDLIKY")

                        elif event.key in (pygame.K_4, pygame.K_KP4):
                            hra.vybrane_menu_idx = 3
                            hra.koupit_suroviny()
                        elif event.key in (pygame.K_5, pygame.K_KP5):
                            hra.vybrane_menu_idx = 4
                            hra.koupit_sporak()
                        elif event.key in (pygame.K_6, pygame.K_KP6):
                            hra.vybrane_menu_idx = 5
                            hra.vylepsit_rychlost()
                        elif event.key in (pygame.K_7, pygame.K_KP7):
                            hra.vybrane_menu_idx = 6
                            hra.vylepsit_kvalitu_nebo_pomocnika()

                        elif event.key == pygame.K_z:
                            hra.vybrane_menu_idx = (hra.vybrane_menu_idx - 1) % pocet_voleb
                        elif event.key in (pygame.K_x, pygame.K_TAB):
                            hra.vybrane_menu_idx = (hra.vybrane_menu_idx + 1) % pocet_voleb
                        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                            hra.provest_akci_vyberu()

                if event.type == pygame.JOYBUTTONDOWN:
                    if hra.reputace <= 0:
                        hra = Hra()
                        hra.spawn_student()
                    elif event.button == 0:
                        hra.provest_akci_vyberu()

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and hra.reputace > 0:
                    pos = pygame.mouse.get_pos()
                    for i, (rect, kod) in enumerate(hra.tlacitka_jidla):
                        if rect.collidepoint(pos):
                            hra.vybrane_menu_idx = i
                            hra.var_jidlo(kod)
                    if hra.btn_suroviny.collidepoint(pos):
                        hra.vybrane_menu_idx = 3
                        hra.koupit_suroviny()
                    elif hra.btn_sporak.collidepoint(pos):
                        hra.vybrane_menu_idx = 4
                        hra.koupit_sporak()
                    elif hra.btn_rychlost.collidepoint(pos):
                        hra.vybrane_menu_idx = 5
                        hra.vylepsit_rychlost()
                    elif hra.btn_kvalita_pomoc.collidepoint(pos):
                        hra.vybrane_menu_idx = 6
                        hra.vylepsit_kvalitu_nebo_pomocnika()

            hra.update(dt, keys)
            hra.draw(OKNO)
            pygame.display.flip()

        pygame.quit()
        sys.exit()

    if __name__ == "__main__":
        main()

except Exception:
    print("\nCHYBA VE HŘE:")
    traceback.print_exc()
    with open("chyba.txt", "w", encoding="utf-8") as f:
        f.write(traceback.format_exc())
    print("\nDetaily chyby byly uloženy do souboru 'chyba.txt'.")
    pygame.quit()
    input("\nStiskni Enter pro zavření okna...")