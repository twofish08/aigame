import pygame
import random
import sys
import traceback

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
    CERNA = (25, 28, 34)
    SEDA_POZADI = (242, 237, 226)
    KUCHYNE_POZADI = (206, 218, 234)
    PULT_BARVA = (118, 74, 38)
    PULT_DESKA = (162, 108, 62)
    ZELENA = (42, 138, 84)
    ZELENA_SVIT = (64, 182, 114)
    CERVENA = (205, 82, 82)
    ZLUTA = (240, 200, 50)
    MODRA = (65, 125, 185)
    MODRA_SVIT = (95, 155, 225)
    FIALOVA = (125, 85, 185)
    FIALOVA_SVIT = (150, 110, 210)
    ORANZOVA = (232, 122, 38)
    KOS_BARVA = (105, 108, 118)
    VYZNACENI = (255, 215, 0)

    try:
        FONT_VELKY = pygame.font.SysFont("arial", 24, bold=True)
        FONT_STREDNI = pygame.font.SysFont("arial", 17, bold=True)
        FONT_MALY = pygame.font.SysFont("arial", 14)
    except Exception:
        FONT_VELKY = pygame.font.Font(None, 30)
        FONT_STREDNI = pygame.font.Font(None, 22)
        FONT_MALY = pygame.font.Font(None, 18)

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
        },
    }

    class Kuchar:
        def __init__(self, x, y):
            self.x = x
            self.y = y
            self.polomer = 22
            self.rychlost = 320
            self.drzi_jidlo = None

        def update(self, keys, dt):
            dx, dy = 0.0, 0.0
            # Pouze WASD (šipky jsou vypnuté)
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

            self.x += dx * self.rychlost * dt
            self.y += dy * self.rychlost * dt

            self.x = max(self.polomer + 12, min(SIRKA - self.polomer - 12, self.x))
            self.y = max(115 + self.polomer, min(475 - self.polomer, self.y))

        def draw(self, surface):
            pygame.draw.ellipse(surface, (180, 170, 150), (self.x - 16, self.y + 12, 32, 12))
            pygame.draw.circle(surface, (230, 120, 180), (int(self.x), int(self.y)), self.polomer)
            pygame.draw.circle(surface, CERNA, (int(self.x), int(self.y)), self.polomer, 2)

            pygame.draw.rect(surface, BILA, (self.x - 12, self.y - 34, 24, 16), border_radius=4)
            pygame.draw.rect(surface, CERNA, (self.x - 12, self.y - 34, 24, 16), 2, border_radius=4)

            if self.drzi_jidlo:
                info = JIDLA[self.drzi_jidlo]
                pygame.draw.circle(surface, info["barva"], (int(self.x), int(self.y - 48)), 14)
                pygame.draw.circle(surface, CERNA, (int(self.x), int(self.y - 48)), 14, 2)
                txt = FONT_MALY.render(info["zkratka"][:2], True, CERNA)
                surface.blit(txt, (self.x - txt.get_width() // 2, self.y - 56))

    class Pomocnik:
        def __init__(self, x, y):
            self.x = x
            self.y = y

        def update(self, dt, hra):
            if hra.pocet_pomocniku <= 0:
                return
            for sporak in hra.sporaky:
                if sporak.vari_se and not sporak.hotovo:
                    sporak.cas_vareni += dt * (0.25 * hra.pocet_pomocniku)
                    if sporak.cas_vareni >= sporak.celkovy_cas:
                        sporak.hotovo = True

        def draw(self, surface, pocet):
            if pocet <= 0:
                return
            for i in range(pocet):
                px = self.x + i * 55
                py = self.y
                pygame.draw.circle(surface, (110, 195, 225), (px, py), 16)
                pygame.draw.circle(surface, CERNA, (px, py), 16, 2)
                pygame.draw.rect(surface, BILA, (px - 9, py - 26, 18, 11), border_radius=3)
                pygame.draw.rect(surface, CERNA, (px - 9, py - 26, 18, 11), 2, border_radius=3)
                txt = FONT_MALY.render("P", True, CERNA)
                surface.blit(txt, (px - txt.get_width() // 2, py - 8))

    class Student:
        def __init__(self, x, y, pozadovane_jidlo, max_trp=30.0):
            self.x = x
            self.y = y
            self.cil_x = x
            self.jidlo = pozadovane_jidlo
            self.max_trpelivost = max_trp
            self.trpelivost = self.max_trpelivost
            self.barva = (random.randint(60, 185), random.randint(105, 225), random.randint(155, 255))

        def update(self, dt):
            if self.x > self.cil_x:
                self.x -= 165 * dt
                if self.x < self.cil_x:
                    self.x = self.cil_x
            self.trpelivost -= dt

        def draw(self, surface):
            pygame.draw.ellipse(surface, (180, 170, 150), (self.x - 15, self.y + 10, 30, 10))
            pygame.draw.circle(surface, self.barva, (int(self.x), int(self.y)), 19)
            pygame.draw.circle(surface, CERNA, (int(self.x), int(self.y)), 19, 2)

            pygame.draw.circle(surface, (255, 220, 185), (int(self.x), int(self.y - 20)), 12)
            pygame.draw.circle(surface, CERNA, (int(self.x), int(self.y - 20)), 12, 2)

            bublina_rect = pygame.Rect(self.x - 32, self.y - 75, 64, 34)
            pygame.draw.rect(surface, BILA, bublina_rect, border_radius=8)
            pygame.draw.rect(surface, CERNA, bublina_rect, 2, border_radius=8)

            info = JIDLA[self.jidlo]
            pygame.draw.circle(surface, info["barva"], (int(self.x), int(self.y - 58)), 8)
            text = FONT_MALY.render(info["zkratka"], True, CERNA)
            surface.blit(text, (self.x - text.get_width() // 2, self.y - 66))

            pomer = max(0.0, self.trpelivost / self.max_trpelivost)
            barva_trp = ZELENA if pomer > 0.5 else (ZLUTA if pomer > 0.25 else CERVENA)
            pygame.draw.rect(surface, CERNA, (self.x - 22, self.y + 24, 44, 6), border_radius=3)
            pygame.draw.rect(surface, barva_trp, (self.x - 21, self.y + 25, int(42 * pomer), 4), border_radius=2)

    class Sporak:
        def __init__(self, x, y, index):
            self.rect = pygame.Rect(x, y, 115, 92)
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
            pygame.draw.rect(surface, (88, 94, 104), self.rect, border_radius=8)
            pygame.draw.rect(surface, CERNA, self.rect, 3, border_radius=8)

            plotynka_barva = ORANZOVA if (self.vari_se and not self.hotovo) else (22, 24, 28)
            pygame.draw.circle(surface, plotynka_barva, self.rect.center, 25)
            pygame.draw.circle(surface, CERNA, self.rect.center, 25, 2)

            if self.vari_se:
                barva_j = JIDLA[self.vari_se]["barva"]
                pygame.draw.circle(surface, barva_j, self.rect.center, 17)

                pomer = min(1.0, self.cas_vareni / self.celkovy_cas)
                pygame.draw.rect(surface, CERNA, (self.rect.x + 12, self.rect.y + 70, 91, 10), border_radius=4)
                barva_bar = ZELENA_SVIT if self.hotovo else ZLUTA
                pygame.draw.rect(surface, barva_bar, (self.rect.x + 13, self.rect.y + 71, int(89 * pomer), 8), border_radius=3)

                if self.hotovo:
                    txt = FONT_MALY.render("HOTOVO!", True, BILA)
                    surface.blit(txt, (self.rect.centerx - txt.get_width() // 2, self.rect.y + 8))
            else:
                txt = FONT_MALY.render(f"Sporák {self.index + 1}", True, BILA)
                surface.blit(txt, (self.rect.centerx - txt.get_width() // 2, self.rect.y + 10))

    class OdpadkovyKos:
        def __init__(self, x, y):
            self.rect = pygame.Rect(x, y, 62, 74)

        def draw(self, surface):
            pygame.draw.rect(surface, KOS_BARVA, self.rect, border_radius=6)
            pygame.draw.rect(surface, CERNA, self.rect, 2, border_radius=6)
            pygame.draw.rect(surface, (78, 80, 90), (self.rect.x - 4, self.rect.y - 6, 70, 10), border_radius=3)
            pygame.draw.rect(surface, CERNA, (self.rect.x - 4, self.rect.y - 6, 70, 10), 2, border_radius=3)

            txt = FONT_MALY.render("KOŠ [E/B]", True, BILA)
            surface.blit(txt, (self.rect.centerx - txt.get_width() // 2, self.rect.centery - 8))

    class Hra:
        def __init__(self):
            self.penize = 320
            self.reputace = 100
            self.den = 1
            self.cas_dne = 0.0
            self.delka_dne = 35.0
            self.obslouzeno_celkem = 0
            self.obslouzeno_dnes = 0
            self.trzby_dnes = 0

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
            self.pomocnik = Pomocnik(560, 165)
            self.sporaky = [Sporak(70, 130, 0), Sporak(198, 130, 1)]
            self.kos = OdpadkovyKos(SIRKA - 85, 135)
            self.studenti = []

            self.vybrane_menu_idx = 0
            self.spawn_timer = 0.0
            self.spawn_interval = 4.2
            self.zprava = "WASD = pohyb | 1/+, 2/ě, 3/š = vaření | Z/X nebo D-Pad + Mezerník = menu bez myši"
            self.zprava_timer = 7.5
            self.shrnuti_dne = None
            self.shrnuti_timer = 0.0

        def cena_jidla(self, typ_jidla):
            return int(JIDLA[typ_jidla]["zaklad_cena"] * (1.0 + (self.uroven_kvality - 1) * 0.25))

        def nastav_zpravu(self, text):
            self.zprava = text
            self.zprava_timer = 3.5

        def spawn_student(self):
            if len(self.studenti) < 6:
                vyber = random.choice(list(JIDLA.keys()))
                max_trp = max(18.0, 32.0 - (self.den - 1) * 1.5)
                novy_student = Student(SIRKA + 40, 415, vyber, max_trp)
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
                self.sporaky.append(Sporak(70 + idx * 128, 130, idx))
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
                f"Konec dne {self.den}: Obslouženo {self.obslouzeno_dnes} | "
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
            self.spawn_interval = max(1.6, self.spawn_interval - 0.3)

        def update(self, dt, keys):
            if self.reputace <= 0:
                return

            if self.zprava_timer > 0:
                self.zprava_timer -= dt
            if self.shrnuti_timer > 0:
                self.shrnuti_timer -= dt
                if self.shrnuti_timer <= 0:
                    self.shrnuti_dne = None

            self.cas_dne += dt
            if self.cas_dne >= self.delka_dne:
                self.ukoncit_den()
                if self.reputace <= 0:
                    return

            self.kuchar.update(keys, dt)
            self.pomocnik.update(dt, self)

            self.spawn_timer += dt
            if self.spawn_timer >= self.spawn_interval:
                self.spawn_timer = 0.0
                self.spawn_student()

            for sporak in self.sporaky:
                sporak.update(dt)

            for student in self.studenti[:]:
                student.update(dt)
                if student.trpelivost <= 0:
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

                        self.nastav_zpravu(f"Doručeno! +{celkem} Kč (včetně spropitného {bonus} Kč)")
                        self.kuchar.drzi_jidlo = None
                        self.studenti.pop(0)
                        self.prepocti_frontu()
                    else:
                        self.nastav_zpravu("Špatné jídlo pro prvního studenta! Odnes do koše [E/B].")

        def draw(self, surface):
            surface.fill(SEDA_POZADI)

            pygame.draw.rect(surface, KUCHYNE_POZADI, (0, 62, SIRKA, 225))
            pygame.draw.line(surface, (175, 185, 200), (0, 62), (SIRKA, 62), 3)

            pygame.draw.rect(surface, PULT_BARVA, (0, 287, SIRKA, 40))
            pygame.draw.rect(surface, PULT_DESKA, (0, 282, SIRKA, 12))
            pygame.draw.rect(surface, CERNA, (0, 282, SIRKA, 45), 3)

            pygame.draw.rect(surface, CERNA, (0, 0, SIRKA, 62))
            txt_penize = FONT_VELKY.render(f"Pokladna: {self.penize} Kč", True, ZLUTA)
            txt_sur = FONT_STREDNI.render(f"Suroviny: {self.suroviny}", True, (140, 225, 255))
            txt_rep = FONT_STREDNI.render(f"Reputace: {self.reputace}%", True, ZELENA_SVIT if self.reputace > 40 else CERVENA)
            zbyva_sec = max(0, int(self.delka_dne - self.cas_dne))
            txt_den = FONT_STREDNI.render(f"Den {self.den} ({zbyva_sec}s) | Kvalita Lvl.{self.uroven_kvality}", True, BILA)

            surface.blit(txt_penize, (18, 16))
            surface.blit(txt_sur, (255, 20))
            surface.blit(txt_rep, (420, 20))
            surface.blit(txt_den, (615, 20))

            for sporak in self.sporaky:
                sporak.draw(surface)
            self.kos.draw(surface)
            self.pomocnik.draw(surface, self.pocet_pomocniku)

            for student in self.studenti:
                student.draw(surface)

            self.kuchar.draw(surface)

            pygame.draw.rect(surface, (42, 47, 57), (0, 495, SIRKA, 245))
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

                pygame.draw.rect(surface, barva_tl, rect, border_radius=10)
                pygame.draw.rect(surface, VYZNACENI if is_sel else CERNA, rect, 5 if is_sel else 3, border_radius=10)

                cena_akt = self.cena_jidla(kod)
                t1 = FONT_STREDNI.render(info["tisk"], True, CERNA)
                t2 = FONT_MALY.render(f"Suroviny: {info['suroviny']} ks", True, CERNA)
                t3 = FONT_MALY.render(f"Cena: {cena_akt} Kč", True, CERNA)
                t4 = FONT_MALY.render(f"Čas: {info['cas']}s", True, CERNA)
                t5 = FONT_MALY.render(info["klavesa_popis"], True, (25, 28, 34))

                surface.blit(t1, (rect.x + 10, rect.y + 10))
                surface.blit(t2, (rect.x + 10, rect.y + 42))
                surface.blit(t3, (rect.x + 10, rect.y + 65))
                surface.blit(t4, (rect.x + 10, rect.y + 88))
                surface.blit(t5, (rect.x + 10, rect.y + 125))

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
                (3, self.btn_suroviny, ORANZOVA, (245, 145, 55), f"[4] +10 Surovin ({self.cena_baleni_surovin} Kč)"),
                (4, self.btn_sporak, MODRA, MODRA_SVIT, f"[5] + Nový sporák ({self.cena_novy_sporak} Kč)"),
                (5, self.btn_rychlost, ZELENA, ZELENA_SVIT, f"[6] Rychlost ({self.cena_upgrade_rychlost} Kč)"),
                (6, self.btn_kvalita_pomoc, FIALOVA, FIALOVA_SVIT, popis_4),
            ]

            for idx_b, rect_b, col_norm, col_hov, label_b in tovarni_tlacitka:
                sel_b = (self.vybrane_menu_idx == idx_b)
                hov_b = rect_b.collidepoint(mys_pos)
                pygame.draw.rect(surface, col_hov if (sel_b or hov_b) else col_norm, rect_b, border_radius=10)
                pygame.draw.rect(surface, VYZNACENI if sel_b else CERNA, rect_b, 5 if sel_b else 3, border_radius=10)
                txt_b = FONT_MALY.render(label_b, True, BILA)
                surface.blit(txt_b, (rect_b.x + 12, rect_b.centery - 8))

            txt_help = FONT_MALY.render(
                "WASD / Páčka: Pohyb | 1/+: Řízek | 2/ě: Rajská | 3/š: Knedlíky | 4-7: Obchod | Z/X / D-Pad + Mezerník: Výběr | E/B: Koš",
                True,
                (205, 212, 224),
            )
            surface.blit(txt_help, (18, 695))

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
                    f"Dosažený den: {self.den} | Obslouženo celkem: {self.obslouzeno_celkem} | Pokladna: {self.penize} Kč",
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

            # Pouze D-Pad pro výběr v menu na ovladači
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

                        # Přímé klávesy jídel (1/+, 2/ě, 3/š)
                        if event.key in (pygame.K_1, pygame.K_KP1, pygame.K_PLUS, pygame.K_KP_PLUS) or znak == "+":
                            hra.vybrane_menu_idx = 0
                            hra.var_jidlo("RIZEK")
                        elif event.key in (pygame.K_2, pygame.K_KP2) or znak == "ě":
                            hra.vybrane_menu_idx = 1
                            hra.var_jidlo("RAJSKA")
                        elif event.key in (pygame.K_3, pygame.K_KP3) or znak == "š":
                            hra.vybrane_menu_idx = 2
                            hra.var_jidlo("KNEDLIKY")

                        # Přímé klávesy pro tycoon tlačítka (4, 5, 6, 7)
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

                        # Navigace v menu bez myši (Z / X / Tab)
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
