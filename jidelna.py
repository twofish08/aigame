import pygame
import random
import sys
import traceback

try:
    # Inicializace Pygame a Joysticků
    pygame.init()
    pygame.joystick.init()

    controller = None
    if pygame.joystick.get_count() > 0:
        controller = pygame.joystick.Joystick(0)
        controller.init()
        print(f"Připojen ovladač: {controller.get_name()}")

    # Nastavení okna
    SIRKA, VYSKA = 950, 700
    OKNO = pygame.display.set_mode((SIRKA, VYSKA))
    pygame.display.set_caption("Školní Jídelna Tycoon 2D - Deluxe Edition")
    FPS = 60

    # Barevná paleta
    BILA = (255, 255, 255)
    CERNA = (30, 30, 35)
    SEDA_POZADI = (245, 240, 230)
    KUCHYNE_POZADI = (210, 220, 235)
    PULT_BARVA = (120, 75, 40)
    PULT_DESKA = (160, 105, 60)
    ZELENA = (46, 139, 87)
    ZELENA_SVIT = (60, 179, 113)
    CERVENA = (205, 92, 92)
    ZLUTA = (238, 203, 55)
    MODRA = (70, 130, 180)
    MODRA_SVIT = (100, 149, 237)
    ORANZOVA = (230, 120, 40)
    KOS_BARVA = (110, 110, 120)
    VYZNACENI = (255, 215, 0)

    try:
        FONT_VELKY = pygame.font.SysFont("arial", 26, bold=True)
        FONT_STREDNI = pygame.font.SysFont("arial", 18, bold=True)
        FONT_MALY = pygame.font.SysFont("arial", 14)
    except:
        FONT_VELKY = pygame.font.Font(None, 32)
        FONT_STREDNI = pygame.font.Font(None, 24)
        FONT_MALY = pygame.font.Font(None, 18)

    JIDLA = {
        "UHO": {"nazev": "UHO s kolínky", "cas": 2.0, "cena": 35, "naklady": 10, "barva": (170, 110, 60)},
        "SVICKOVA": {"nazev": "Svíčková na smetaně", "cas": 4.0, "cena": 65, "naklady": 25, "barva": (220, 140, 40)},
        "BUCHTICKY": {"nazev": "Buchtičky se šodó", "cas": 3.0, "cena": 50, "naklady": 15, "barva": (240, 215, 90)}
    }

    class Kuchar:
        def __init__(self, x, y):
            self.x = x
            self.y = y
            self.polomer = 22
            self.rychlost = 320
            self.drzi_jidlo = None

        def update(self, keys, dt):
            dx, dy = 0, 0
            if keys[pygame.K_w] or keys[pygame.K_UP]:
                dy -= 1
            if keys[pygame.K_s] or keys[pygame.K_DOWN]:
                dy += 1
            if keys[pygame.K_a] or keys[pygame.K_LEFT]:
                dx -= 1
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
                dx += 1

            if controller:
                try:
                    j_x = controller.get_axis(0)
                    j_y = controller.get_axis(1)
                    if abs(j_x) > 0.2:
                        dx += j_x
                    if abs(j_y) > 0.2:
                        dy += j_y
                except:
                    pass

            if dx != 0 and dy != 0:
                length = (dx**2 + dy**2)**0.5
                dx /= length
                dy /= length

            self.x += dx * self.rychlost * dt
            self.y += dy * self.rychlost * dt

            self.x = max(self.polomer + 10, min(SIRKA - self.polomer - 10, self.x))
            self.y = max(110 + self.polomer, min(480 - self.polomer, self.y))

        def draw(self, surface):
            pygame.draw.ellipse(surface, (180, 170, 150), (self.x - 16, self.y + 12, 32, 12))
            pygame.draw.circle(surface, (230, 120, 180), (int(self.x), int(self.y)), self.polomer)
            pygame.draw.circle(surface, CERNA, (int(self.x), int(self.y)), self.polomer, 2)
            
            pygame.draw.rect(surface, BILA, (self.x - 12, self.y - 34, 24, 16), border_radius=4)
            pygame.draw.rect(surface, CERNA, (self.x - 12, self.y - 34, 24, 16), 2, border_radius=4)

            if self.drzi_jidlo:
                barva = JIDLA[self.drzi_jidlo]["barva"]
                pygame.draw.circle(surface, barva, (int(self.x), int(self.y - 48)), 14)
                pygame.draw.circle(surface, CERNA, (int(self.x), int(self.y - 48)), 14, 2)
                txt = FONT_MALY.render(self.drzi_jidlo[:2], True, CERNA)
                surface.blit(txt, (self.x - txt.get_width() // 2, self.y - 56))


    class Student:
        def __init__(self, x, y, pozadovane_jidlo):
            self.x = x
            self.y = y
            self.cil_x = x
            self.jidlo = pozadovane_jidlo
            self.max_trpelivost = 32.0
            self.trpelivost = self.max_trpelivost
            self.barva = (random.randint(60, 180), random.randint(100, 220), random.randint(150, 255))

        def update(self, dt):
            if self.x > self.cil_x:
                self.x -= 160 * dt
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
            
            barva_jidla = JIDLA[self.jidlo]["barva"]
            pygame.draw.circle(surface, barva_jidla, (int(self.x), int(self.y - 58)), 8)
            text = FONT_MALY.render(self.jidlo[:3], True, CERNA)
            surface.blit(text, (self.x - text.get_width() // 2, self.y - 66))

            pomer = max(0, self.trpelivost / self.max_trpelivost)
            barva_trp = ZELENA if pomer > 0.5 else (ZLUTA if pomer > 0.25 else CERVENA)
            pygame.draw.rect(surface, CERNA, (self.x - 22, self.y + 24, 44, 6), border_radius=3)
            pygame.draw.rect(surface, barva_trp, (self.x - 21, self.y + 25, int(42 * pomer), 4), border_radius=2)


    class Sporak:
        def __init__(self, x, y, index):
            self.rect = pygame.Rect(x, y, 120, 95)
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
            pygame.draw.rect(surface, (90, 95, 105), self.rect, border_radius=8)
            pygame.draw.rect(surface, CERNA, self.rect, 3, border_radius=8)
            
            plotynka_barva = ORANZOVA if (self.vari_se and not self.hotovo) else (20, 20, 25)
            pygame.draw.circle(surface, plotynka_barva, self.rect.center, 26)
            pygame.draw.circle(surface, CERNA, self.rect.center, 26, 2)

            if self.vari_se:
                barva_j = JIDLA[self.vari_se]["barva"]
                pygame.draw.circle(surface, barva_j, self.rect.center, 18)
                
                pomer = min(1.0, self.cas_vareni / self.celkovy_cas)
                pygame.draw.rect(surface, CERNA, (self.rect.x + 12, self.rect.y + 72, 96, 10), border_radius=4)
                barva_bar = ZELENA_SVIT if self.hotovo else ZLUTA
                pygame.draw.rect(surface, barva_bar, (self.rect.x + 13, self.rect.y + 73, int(94 * pomer), 8), border_radius=3)
                
                if self.hotovo:
                    txt = FONT_MALY.render("HOTOVO!", True, BILA)
                    surface.blit(txt, (self.rect.centerx - txt.get_width() // 2, self.rect.y + 8))
            else:
                txt = FONT_MALY.render(f"Sporák {self.index + 1}", True, BILA)
                surface.blit(txt, (self.rect.centerx - txt.get_width() // 2, self.rect.y + 10))


    class OdpadkovyKos:
        def __init__(self, x, y):
            self.rect = pygame.Rect(x, y, 60, 75)

        def draw(self, surface):
            pygame.draw.rect(surface, KOS_BARVA, self.rect, border_radius=6)
            pygame.draw.rect(surface, CERNA, self.rect, 2, border_radius=6)
            pygame.draw.rect(surface, (80, 80, 90), (self.rect.x - 4, self.rect.y - 6, 68, 10), border_radius=3)
            pygame.draw.rect(surface, CERNA, (self.rect.x - 4, self.rect.y - 6, 68, 10), 2, border_radius=3)
            
            txt = FONT_MALY.render("KOŠ [E/B]", True, BILA)
            surface.blit(txt, (self.rect.centerx - txt.get_width() // 2, self.rect.centery - 8))


    class Hra:
        def __init__(self):
            self.penize = 180
            self.reputace = 100
            self.den = 1
            self.obslouzeno_dnes = 0
            
            self.rychlost_vareni = 1.0
            self.cena_upgrade_rychlost = 120
            self.cena_novy_sporak = 200
            
            self.kuchar = Kuchar(250, 360)
            self.sporaky = [Sporak(80, 130, 0), Sporak(220, 130, 1)]
            self.kos = OdpadkovyKos(SIRKA - 90, 130)
            self.studenti = []
            
            self.vybrane_menu_idx = 0
            
            self.spawn_timer = 0.0
            self.spawn_interval = 4.5
            self.zprava = "Páčka/WASD = pohyb | D-Pad = výběr v menu | A/Mezerník = vaření/akce | B = koš"
            self.zprava_timer = 8.0

        def nastav_zpravu(self, text):
            self.zprava = text
            self.zprava_timer = 3.5

        def spawn_student(self):
            if len(self.studenti) < 6:
                vyber = random.choice(list(JIDLA.keys()))
                novy_student = Student(SIRKA + 40, 415, vyber)
                self.studenti.append(novy_student)
                self.prepocti_frontu()

        def prepocti_frontu(self):
            for i, student in enumerate(self.studenti):
                student.cil_x = 280 + i * 95

        def var_jidlo(self, typ_jidla):
            naklady = JIDLA[typ_jidla]["naklady"]
            if self.penize < naklady:
                self.nastav_zpravu("Nemáš dost peněz na suroviny!")
                return

            for sporak in self.sporaky:
                if sporak.vari_se is None:
                    self.penize -= naklady
                    sporak.zacit_varit(typ_jidla, self.rychlost_vareni)
                    self.nastav_zpravu(f"Vaří se: {JIDLA[typ_jidla]['nazev']}")
                    return
            self.nastav_zpravu("Všechny sporáky jsou obsazené!")

        def koupit_sporak(self):
            if len(self.sporaky) >= 4:
                self.nastav_zpravu("Máš maximum sporáků (4)!")
                return
            if self.penize >= self.cena_novy_sporak:
                self.penize -= self.cena_novy_sporak
                idx = len(self.sporaky)
                self.sporaky.append(Sporak(80 + idx * 140, 130, idx))
                self.cena_novy_sporak = int(self.cena_novy_sporak * 1.6)
                self.nastav_zpravu("Zakoupen nový sporák!")
            else:
                self.nastav_zpravu("Nedostatek peněz na nový sporák!")

        def vylepsit_rychlost(self):
            if self.penize >= self.cena_upgrade_rychlost:
                self.penize -= self.cena_upgrade_rychlost
                self.rychlost_vareni += 0.25
                self.cena_upgrade_rychlost = int(self.cena_upgrade_rychlost * 1.5)
                self.nastav_zpravu("Kuchařka a sporáky jsou nyní rychlejší!")
            else:
                self.nastav_zpravu("Nedostatek peněz na vylepšení!")

        def vyhodit_jidlo(self):
            if self.kuchar.drzi_jidlo:
                self.kuchar.drzi_jidlo = None
                self.nastav_zpravu("Nechtěné jídlo vyhozeno do koše.")

        def provest_akci_vyberu(self):
            klice_jidel = list(JIDLA.keys())
            if self.vybrane_menu_idx < len(klice_jidel):
                self.var_jidlo(klice_jidel[self.vybrane_menu_idx])
            elif self.vybrane_menu_idx == 3:
                self.koupit_sporak()
            elif self.vybrane_menu_idx == 4:
                self.vylepsit_rychlost()

        def update(self, dt, keys):
            if self.reputace <= 0:
                return

            if self.zprava_timer > 0:
                self.zprava_timer -= dt

            self.kuchar.update(keys, dt)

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
                    self.reputace -= 15
                    self.prepocti_frontu()
                    self.nastav_zpravu("Student odešel naštvaný! Reputace -15 %")

            for sporak in self.sporaky:
                if sporak.hotovo and self.kuchar.drzi_jidlo is None:
                    vzdalenost = ((self.kuchar.x - sporak.rect.centerx)**2 + (self.kuchar.y - sporak.rect.centery)**2)**0.5
                    if vzdalenost < 55:
                        self.kuchar.drzi_jidlo = sporak.vari_se
                        sporak.vari_se = None
                        sporak.hotovo = False
                        sporak.cas_vareni = 0.0
                        self.nastav_zpravu(f"Vzato na tác: {JIDLA[self.kuchar.drzi_jidlo]['nazev']}")

            kos_vzd = ((self.kuchar.x - self.kos.rect.centerx)**2 + (self.kuchar.y - self.kos.rect.centery)**2)**0.5
            if kos_vzd < 55 and self.kuchar.drzi_jidlo:
                b_pressed = False
                if controller:
                    try:
                        b_pressed = controller.get_button(1) # Tlačítko B / Circle
                    except:
                        pass
                if keys[pygame.K_e] or b_pressed:
                    self.vyhodit_jidlo()

            if self.kuchar.drzi_jidlo and self.studenti:
                prvni_student = self.studenti[0]
                vzdalenost = ((self.kuchar.x - prvni_student.x)**2 + (self.kuchar.y - prvni_student.y)**2)**0.5
                if vzdalenost < 55:
                    if prvni_student.jidlo == self.kuchar.drzi_jidlo:
                        zisk = JIDLA[self.kuchar.drzi_jidlo]["cena"]
                        bonus = int((prvni_student.trpelivost / prvni_student.max_trpelivost) * 12)
                        self.penize += (zisk + bonus)
                        self.reputace = min(100, self.reputace + 2)
                        self.obslouzeno_dnes += 1
                        
                        self.nastav_zpravu(f"Obslouženo! +{zisk + bonus} Kč")
                        self.kuchar.drzi_jidlo = None
                        self.studenti.pop(0)
                        self.prepocti_frontu()

                        if self.obslouzeno_dnes % 5 == 0:
                            self.den += 1
                            self.spawn_interval = max(1.5, self.spawn_interval - 0.25)
                    else:
                        self.nastav_zpravu("Tento student chce jiné jídlo! Dojdi do koše [E/B].")

        def draw(self, surface):
            surface.fill(SEDA_POZADI)

            pygame.draw.rect(surface, KUCHYNE_POZADI, (0, 60, SIRKA, 230))
            pygame.draw.line(surface, (180, 190, 205), (0, 60), (SIRKA, 60), 3)

            pygame.draw.rect(surface, PULT_BARVA, (0, 290, SIRKA, 40))
            pygame.draw.rect(surface, PULT_DESKA, (0, 285, SIRKA, 12))
            pygame.draw.rect(surface, CERNA, (0, 285, SIRKA, 45), 3)

            pygame.draw.rect(surface, CERNA, (0, 0, SIRKA, 60))
            txt_penize = FONT_VELKY.render(f"Pokladna: {self.penize} Kč", True, ZLUTA)
            txt_rep = FONT_VELKY.render(f"Reputace: {self.reputace} %", True, ZELENA_SVIT if self.reputace > 40 else CERVENA)
            txt_den = FONT_STREDNI.render(f"Den: {self.den} | Obslouženo: {self.obslouzeno_dnes}", True, BILA)
            
            surface.blit(txt_penize, (20, 15))
            surface.blit(txt_rep, (330, 16))
            surface.blit(txt_den, (640, 18))

            for sporak in self.sporaky:
                sporak.draw(surface)
            self.kos.draw(surface)

            for student in self.studenti:
                student.draw(surface)

            self.kuchar.draw(surface)

            pygame.draw.rect(surface, (45, 50, 60), (0, 500, SIRKA, 200))
            pygame.draw.line(surface, CERNA, (0, 500), (SIRKA, 500), 3)

            myš_pos = pygame.mouse.get_pos()
            self.tlacitka_jidla = []
            x_offset = 25
            
            idx_tlacitka = 0
            for kod, info in JIDLA.items():
                rect = pygame.Rect(x_offset, 520, 175, 150)
                
                barva_tl = info["barva"]
                is_selected = (self.vybrane_menu_idx == idx_tlacitka)
                if rect.collidepoint(myš_pos):
                    barva_tl = (min(255, barva_tl[0]+30), min(255, barva_tl[1]+30), min(255, barva_tl[2]+30))

                pygame.draw.rect(surface, barva_tl, rect, border_radius=10)
                otoceni_or = VYZNACENI if is_selected else CERNA
                tloustka = 5 if is_selected else 3
                pygame.draw.rect(surface, otoceni_or, rect, tloustka, border_radius=10)
                
                t1 = FONT_STREDNI.render(info["nazev"].split()[0], True, CERNA)
                t2 = FONT_MALY.render(f"Náklady: {info['naklady']} Kč", True, CERNA)
                t3 = FONT_MALY.render(f"Prodej: {info['cena']} Kč", True, CERNA)
                t4 = FONT_MALY.render(f"Čas vaření: {info['cas']}s", True, CERNA)
                t5 = FONT_MALY.render("[Klik / Tlačítko A]", True, (40, 40, 45))
                
                surface.blit(t1, (rect.x + 12, rect.y + 12))
                surface.blit(t2, (rect.x + 12, rect.y + 45))
                surface.blit(t3, (rect.x + 12, rect.y + 68))
                surface.blit(t4, (rect.x + 12, rect.y + 91))
                surface.blit(t5, (rect.x + 12, rect.y + 120))
                
                self.tlacitka_jidla.append((rect, kod))
                x_offset += 190
                idx_tlacitka += 1

            self.btn_sporak = pygame.Rect(600, 520, 310, 65)
            is_sel_sporak = (self.vybrane_menu_idx == 3)
            pygame.draw.rect(surface, MODRA_SVIT if (self.btn_sporak.collidepoint(myš_pos) or is_sel_sporak) else MODRA, self.btn_sporak, border_radius=10)
            pygame.draw.rect(surface, VYZNACENI if is_sel_sporak else CERNA, self.btn_sporak, 5 if is_sel_sporak else 3, border_radius=10)
            txt_sp = FONT_STREDNI.render(f"+ Nový sporák ({self.cena_novy_sporak} Kč)", True, BILA)
            surface.blit(txt_sp, (self.btn_sporak.x + 20, self.btn_sporak.y + 20))

            self.btn_rychlost = pygame.Rect(600, 600, 310, 65)
            is_sel_rych = (self.vybrane_menu_idx == 4)
            pygame.draw.rect(surface, (70, 205, 130) if (self.btn_rychlost.collidepoint(myš_pos) or is_sel_rych) else ZELENA, self.btn_rychlost, border_radius=10)
            pygame.draw.rect(surface, VYZNACENI if is_sel_rych else CERNA, self.btn_rychlost, 5 if is_sel_rych else 3, border_radius=10)
            txt_ry = FONT_STREDNI.render(f"Rychlejší kuchařka/vaření ({self.cena_upgrade_rychlost} Kč)", True, BILA)
            surface.blit(txt_ry, (self.btn_rychlost.x + 20, self.btn_rychlost.y + 20))

            if self.zprava_timer > 0:
                msg_surf = FONT_STREDNI.render(self.zprava, True, CERNA)
                bg_rect = pygame.Rect(SIRKA // 2 - msg_surf.get_width() // 2 - 15, 460, msg_surf.get_width() + 30, 30)
                pygame.draw.rect(surface, (255, 255, 220), bg_rect, border_radius=6)
                pygame.draw.rect(surface, CERNA, bg_rect, 2, border_radius=6)
                surface.blit(msg_surf, (SIRKA // 2 - msg_surf.get_width() // 2, 464))

            if self.reputace <= 0:
                overlay = pygame.Surface((SIRKA, VYSKA), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 200))
                surface.blit(overlay, (0, 0))
                
                go_txt = FONT_VELKY.render("KONEC HRY! Ředitel kvůli stížnostem zavřel jídelnu.", True, CERVENA)
                skore_txt = FONT_STREDNI.render(f"Přežil jsi {self.den} dní a obsloužil {self.obslouzeno_dnes} studentů.", True, BILA)
                restart_txt = FONT_MALY.render("Stiskni [R] / [Start] pro novou hru nebo [ESC] pro ukončení.", True, ZLUTA)
                
                surface.blit(go_txt, (SIRKA // 2 - go_txt.get_width() // 2, VYSKA // 2 - 50))
                surface.blit(skore_txt, (SIRKA // 2 - skore_txt.get_width() // 2, VYSKA // 2))
                surface.blit(restart_txt, (SIRKA // 2 - restart_txt.get_width() // 2, VYSKA // 2 + 50))


    def main():
        clock = pygame.time.Clock()
        hra = Hra()
        hra.spawn_student()

        bezi = True
        dpad_cooldown = 0.0

        while bezi:
            dt = clock.tick(FPS) / 1000.0
            keys = pygame.key.get_pressed()

            if dpad_cooldown > 0:
                dpad_cooldown -= dt

            # Výhradní ovládání výběru v menu přes D-Pad (křížek na ovladači)
            if controller:
                try:
                    hats = controller.get_hat(0) if controller.get_numhats() > 0 else (0,0)
                    
                    if dpad_cooldown <= 0:
                        if hats[0] == 1:  # D-Pad Doprava
                            hra.vybrane_menu_idx = (hra.vybrane_menu_idx + 1) % 5
                            dpad_cooldown = 0.2
                        elif hats[0] == -1: # D-Pad Doleva
                            hra.vybrane_menu_idx = (hra.vybrane_menu_idx - 1) % 5
                            dpad_cooldown = 0.2
                except:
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
                    if event.key == pygame.K_LEFT:
                        hra.vybrane_menu_idx = (hra.vybrane_menu_idx - 1) % 5
                    if event.key == pygame.K_RIGHT:
                        hra.vybrane_menu_idx = (hra.vybrane_menu_idx + 1) % 5
                    if event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        if hra.reputace > 0:
                            hra.provest_akci_vyberu()

                if event.type == pygame.JOYBUTTONDOWN:
                    if hra.reputace <= 0:
                        hra = Hra()
                        hra.spawn_student()
                    else:
                        # Tlačítko A (index 0) potvrdí volbu
                        if event.button == 0:
                            hra.provest_akci_vyberu()

                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and hra.reputace > 0:
                    pos = pygame.mouse.get_pos()

                    for i, (rect, kod) in enumerate(hra.tlacitka_jidla):
                        if rect.collidepoint(pos):
                            hra.vybrane_menu_idx = i
                            hra.var_jidlo(kod)

                    if hra.btn_sporak.collidepoint(pos):
                        hra.vybrane_menu_idx = 3
                        hra.koupit_sporak()
                    if hra.btn_rychlost.collidepoint(pos):
                        hra.vybrane_menu_idx = 4
                        hra.vylepsit_rychlost()

            hra.update(dt, keys)
            hra.draw(OKNO)
            pygame.display.flip()

        pygame.quit()
        sys.exit()

    if __name__ == "__main__":
        main()

except Exception as e:
    print("\nCHYBA VE HŘE:")
    traceback.print_exc()
    with open("chyba.txt", "w", encoding="utf-8") as f:
        f.write(traceback.format_exc())
    print("\nDetaily chyby byly uloženy do souboru 'chyba.txt'.")
    pygame.quit()
    input("\nStiskni Enter pro zavření okna...")