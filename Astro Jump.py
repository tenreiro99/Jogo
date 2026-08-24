# -*- coding: utf-8 -*-
"""
Created on Sun Nov  9 01:46:56 2025

@author: tenreiro
"""

import pygame
import sys
import random
import math
import os

os.environ["SDL_AUDIODRIVER"] = "directsound"

pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
pygame.mixer.init()

# Configurações da Tela
LARGURA = 800
ALTURA = 600
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Astro Jump")
FPS = 60
clock = pygame.time.Clock()

# Cores
BRANCO = (255,255,255)
PRETO = (0,0,0)
AZUL_ESCURO = (10, 10, 40)
AZUL = (80, 150, 255)
VERMELHO = (255, 80, 80)
AMARELO = (255, 255, 0)

# Efeitos sonoros
volume_geral = 0.5

som_select = pygame.mixer.Sound("bip.mp3")
som_new_record = pygame.mixer.Sound("record.mp3")
som_rank = pygame.mixer.Sound("bip.mp3")
som_jump = pygame.mixer.Sound("jump.mp3")

som_new_record.set_volume(volume_geral)
som_rank.set_volume(volume_geral)
som_jump.set_volume(volume_geral)

novo_recorde = False

#------ Ranking --------
def carregar_ranking():
    ranking = []
    try:
        with open("ranking.txt", "r") as f:
            for linha in f:
                nome, pontos = linha.strip().split(";")
                ranking.append((nome, int(pontos)))
    except:
        pass
    return ranking

def salvar_ranking(nome, pontos):
    ranking = carregar_ranking()
    ranking.append((nome, pontos))
    
    # Ordena do maior para o menor
    ranking.sort(key=lambda x: x[1], reverse=True)
    
    # mantém só top 10
    ranking = ranking[:10]
    
    with open("ranking.txt", "w") as f:
        for n, p in ranking:
            f.write(f"{n};{p}\n")
            
def recorde_do_ranking():
    ranking = carregar_ranking()
    if ranking:
        return ranking[0][1]
    return 0

#------------------------------
# Função do Menu Inicial
#------------------------------

def tela_nickname():
    fonte_titulo = pygame.font.SysFont("Arial", 54, bold=True)
    fonte = pygame.font.SysFont("Arial", 38, bold=True)
    fonte_info = pygame.font.SysFont("Arial", 22)
    
    nick = ""
    estrelas = [[random.randint(0, LARGURA), random.randint(0, ALTURA), random.randint(1,3)] for _ in range(80)]
    
    while True:
        tela.fill((5,5,25))
        
        #----- fundo estrelado -----
        for e in estrelas:
            pygame.draw.circle(tela, (200,200,255), (e[0], e[1]), e[2])
            e[1] += e[2]
            if e[1] > ALTURA:
                e[0] = random.randint(0, LARGURA)
                e[1] = 0
            
        # Titulo com glow
        titulo = fonte_titulo.render("DIGITE SEU NOME", True, (120,200,255))
        tela.blit(titulo, (LARGURA//2 - titulo.get_width()//2, 100))
        
        # Caixa de texto
        caixa = pygame.Rect(LARGURA//2 - 220, 260, 440, 70)
        pygame.draw.rect(tela, (20, 20, 50), caixa, border_radius=14)
        pygame.draw.rect(tela, (120,180,255), caixa, 3, border_radius=14)
        
        texto = fonte.render(nick, True, (255,255,255))
        tela.blit(texto, (caixa.x + 15, caixa.y + 15))
        
        info = fonte_info.render("ENTER para continuar", True, (180,180,200))
        tela.blit(info, (LARGURA//2 - info.get_width()//2, 360))
        
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
                
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_RETURN and nick != "":
                    return nick
                elif e.key == pygame.K_BACKSPACE:
                    nick = nick[:-1]
                elif len(nick) < 12 and e.unicode.isprintable():
                    nick += e.unicode.upper()
                    
        pygame.display.update()
        clock.tick(60)
        
def texto_piscando(texto, fonte, cor, x, y):
    if (pygame.time.get_ticks() // 400) % 2 == 0:
        txt = fonte.render(texto, True, cor)
        tela.blit(txt, (x - txt.get_width()//2, y))
        
def tela_ranking():
    fonte_titulo = pygame.font.SysFont("Arial", 60, bold=True)
    fonte = pygame.font.SysFont("Arial", 34)
    fonte_btn = pygame.font.SysFont("Arial", 30, bold=True)
    
    ranking = carregar_ranking()
    
    explosao = []
    
    som_rank.play()
    
    if novo_recorde and ranking:
        som_new_record.play()
        for _ in range(80):
            explosao.append(EstrelaExplosao(LARGURA//2, 160))
    
    estrelas = [[random.randint(0, LARGURA), random.randint(0, ALTURA), random.randint(1,2)] for _ in range(90)]
    
    botao_voltar = pygame.Rect(LARGURA//2 - 120, 500, 240, 60)
    
    clock_rgb = 0
    
    planeta_x = -200
    planeta_y = ALTURA - 150
    planeta_vel = 0.3
    
    while True:
        tela.fill((5,5,25))
        
        clock_rgb += 0.05
        
        # -------- ANIMAÇÃO DO PLANETA ----------
        planeta_x += planeta_vel
        if planeta_x > LARGURA + 200:
            planeta_x = -300
            planeta_y = random.randint(200, ALTURA - 80)

        pygame.draw.circle(tela, (255,80,80), (int(planeta_x), planeta_y), 180)
        pygame.draw.circle(tela, (200,60,60), (int(planeta_x), planeta_y), 150)
        
        # Fundo estrelado
        for e in estrelas:
            pygame.draw.circle(tela, (180,180,255), (e[0], e[1]), e[2])
            e[1] += e [2]
            if e[1] > ALTURA:
                e[0] = random.randint(0, LARGURA)
                e[1] = 0
        
        titulo = fonte_titulo.render("HALL DA FAMA", True, (255,210,120))
        tela.blit(titulo, (LARGURA//2 - titulo.get_width()//2, 25))
        
        if novo_recorde:
            desenhar_banner_recorde(LARGURA//2, 100, pygame.time.get_ticks())
            
        # painel
        painel = pygame.Rect(LARGURA//2 - 260, 130, 520, 350)
        pygame.draw.rect(tela,(15,14,40), painel, border_radius=18)
        pygame.draw.rect(tela, (255,180,80), painel, 3, border_radius=18)
        
        if not ranking:
            vazio = fonte.render("Nenhum recorde ainda", True, (180,180,200))
            tela.blit(vazio, (LARGURA//2 - vazio.get_width()//2, painel.centery - 15))
        else:
            fonte_linha = pygame.font.SysFont("Arial", 26)
            y = 150
            espaco_linha = min(32, (painel.height - 30) // len(ranking))
            for i, (nome, pontos) in enumerate(ranking):
                
                if i < 3:
                    desenhar_medalha(i+1, LARGURA//2 - 190, y + espaco_linha//2)
                    
                # Cor RGB para o nome
                r = int((math.sin(clock_rgb + i) + 1) * 127)
                g = int((math.sin(clock_rgb + i + 2) + 1) * 127)
                b = int((math.sin(clock_rgb + i + 4) + 1) * 127)
                cor_nome = (r, g, b)
                
                # Texto
                txt_pos = fonte_linha.render(f"{i+1:2d}.", True, (200,200,255))
                txt_nome = fonte_linha.render(nome, True, cor_nome)
                txt_pts = fonte_linha.render(str(pontos), True, (255,180,120))
                
                tela.blit(txt_pos, (LARGURA//2 - 240, y))
                tela.blit(txt_nome, (LARGURA//2 - 170, y))
                tela.blit(txt_pts, (LARGURA//2 + 220 - txt_pts.get_width(), y))
                
                y += espaco_linha
                
        pygame.draw.rect(tela, (30,30,60), botao_voltar, border_radius=14)
        
        
        txt_btn = fonte_btn.render("VOLTAR", True, (255,180,180))
        tela.blit(txt_btn, (botao_voltar.x + 65, botao_voltar.y + 15))
        
        for e in explosao[:]:
            e.update()
            e.draw()
            if e.life <= 0:
                explosao.remove(e)
        
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit(); sys.exit()
                
            if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                if botao_voltar.collidepoint(e.pos):
                    return
                
        pygame.display.update()
        clock.tick(60)
        
def desenhar_medalha(pos, x, y):
    if pos == 1:
        cor = (255, 215, 0) # ouro
    elif pos == 2:
        cor = (200, 200, 200) # prata
    elif pos == 3:
        cor = (205, 127, 50) # bronze
    else:
        return
    
    # medalha
    pygame.draw.circle(tela, cor, (x,y), 10)
    pygame.draw.circle(tela, (255, 255, 255), (x,y), 10, 2)
    
def desenhar_engrenagem(cx, cy, raio, cor):
    """Desenha um ícone de engrenagem simples usando formas do pygame
    (evita depender de um caractere Unicode que pode não existir na fonte)."""
    num_dentes = 8
    raio_dente = raio * 0.34
    for i in range(num_dentes):
        ang = (2 * math.pi / num_dentes) * i
        x = cx + math.cos(ang) * raio
        y = cy + math.sin(ang) * raio
        pygame.draw.circle(tela, cor, (int(x), int(y)), int(raio_dente))

    pygame.draw.circle(tela, cor, (cx, cy), int(raio * 0.78))
    pygame.draw.circle(tela, (20, 20, 40), (cx, cy), int(raio * 0.38))


def desenhar_banner_recorde(x, y, tempo_ms):
    """Banner de 'novo recorde' com brilho pulsante suave, no lugar do
    texto que piscava rápido e feio."""
    fonte = pygame.font.SysFont("Arial", 42, bold=True)
    escala = 1 + 0.08 * math.sin(tempo_ms / 220)

    base = fonte.render("NOVO RECORDE!", True, (255, 220, 110))
    sombra = fonte.render("NOVO RECORDE!", True, (110, 60, 0))

    largura = max(1, int(base.get_width() * escala))
    altura = max(1, int(base.get_height() * escala))
    base = pygame.transform.smoothscale(base, (largura, altura))
    sombra = pygame.transform.smoothscale(sombra, (largura, altura))

    caixa = pygame.Rect(0, 0, largura + 50, altura + 24)
    caixa.center = (x, y)

    fundo = pygame.Surface((caixa.width, caixa.height), pygame.SRCALPHA)
    pygame.draw.rect(fundo, (45, 30, 10, 170), fundo.get_rect(), border_radius=18)
    brilho = int(80 + 60 * (math.sin(tempo_ms / 220) + 1) / 2)
    pygame.draw.rect(fundo, (255, 200, 90, brilho + 60), fundo.get_rect(), 3, border_radius=18)
    tela.blit(fundo, caixa.topleft)

    tela.blit(sombra, (x - largura // 2 + 3, y - altura // 2 + 3))
    tela.blit(base, (x - largura // 2, y - altura // 2))


def explosao_estrelas():
    estrelas = []
    for _ in range(120):
        estrelas.append({
            "x": LARGURA//2,
            "y": ALTURA//2,
            "vx": random.uniform(-6, 6),
            "vy": random.uniform(-6, 6),
            "vida": random.uniform(20,40)
        })
        
    for quadro in range(110):
        tela.fill((5,5,25))
        for e in estrelas:
            e["x"] += e["vx"]
            e["y"] += e["vy"]
            e["vida"] -= 1
            if e["vida"] > 0:
                pygame.draw.circle(
                    tela,
                    (255, 220, 120),
                    (int(e["x"]), int(e["y"])),
                    2
                )
        
        desenhar_banner_recorde(LARGURA//2, ALTURA//2 - 80, quadro * 16)
        
        pygame.display.update()
        clock.tick(60)
        
def atualizar_volumes():
    """Aplica o volume atual à música e a todos os efeitos sonoros."""
    pygame.mixer.music.set_volume(volume_geral)
    som_select.set_volume(volume_geral)
    som_new_record.set_volume(volume_geral)
    som_rank.set_volume(volume_geral)
    som_jump.set_volume(volume_geral)


def tela_configuracoes():
    global volume_geral
    
    fonte_titulo = pygame.font.SysFont("Arial", 44, bold=True)
    fonte = pygame.font.SysFont("Arial", 28, bold=True)
    fonte_secao = pygame.font.SysFont("Arial", 24, bold=True)
    fonte_info = pygame.font.SysFont("Arial", 22)
    
    botao_voltar = pygame.Rect(LARGURA//2 - 120, 500, 240, 60)
    
    rodando = True
    
    while rodando:
        tela.fill((5, 5, 20))
        
        titulo = fonte_titulo.render("CONFIGURAÇÕES", True, (180, 220, 255))
        tela.blit(titulo, (LARGURA//2 - titulo.get_width()//2, 40))
        
        # ---------------- VOLUME ----------------
        secao_vol = fonte_secao.render("VOLUME", True, (255, 200, 100))
        tela.blit(secao_vol, (LARGURA//2 - 150, 120))
        
        barra_x = LARGURA//2 - 150
        barra_y = 195
        largura_barra = 300
        
        pygame.draw.rect(tela, (50,50,80), (barra_x, barra_y, largura_barra, 10), border_radius=5)
        pygame.draw.rect(
            tela,
            (120,180,255),
            (barra_x, barra_y, int(largura_barra * volume_geral), 10),
            border_radius=5
        )
        pygame.draw.circle(
            tela, (255,255,255),
            (barra_x + int(largura_barra * volume_geral), barra_y + 5), 9
        )
        
        texto_vol = fonte.render(f"{int(volume_geral*100)}%", True, (255,255,255))
        tela.blit(texto_vol, (LARGURA//2 - texto_vol.get_width()//2, 155))
        
        dica_vol = fonte_info.render("Use as setas ESQUERDA / DIREITA", True, (150,150,180))
        tela.blit(dica_vol, (LARGURA//2 - dica_vol.get_width()//2, 220))
        
        # ---------------- CONTROLES ----------------
        secao_ctrl = fonte_secao.render("CONTROLES", True, (255, 200, 100))
        tela.blit(secao_ctrl, (LARGURA//2 - 150, 280))
        
        linhas_controle = [
            ("ESPAÇO", "Pular (Jogador 1)"),
            ("W", "Pular (Jogador 2)"),
            ("MOUSE", "Clicar nos botões"),
        ]
        
        y_ctrl = 320
        for tecla, acao in linhas_controle:
            caixa_tecla = pygame.Rect(LARGURA//2 - 150, y_ctrl, 130, 40)
            pygame.draw.rect(tela, (30,30,60), caixa_tecla, border_radius=10)
            pygame.draw.rect(tela, (120,180,255), caixa_tecla, 2, border_radius=10)
            
            txt_tecla = fonte_info.render(tecla, True, (200,220,255))
            tela.blit(
                txt_tecla,
                (caixa_tecla.centerx - txt_tecla.get_width()//2,
                 caixa_tecla.centery - txt_tecla.get_height()//2)
            )
            
            txt_acao = fonte_info.render(acao, True, (220,220,220))
            tela.blit(
                txt_acao,
                (caixa_tecla.right + 20, caixa_tecla.centery - txt_acao.get_height()//2)
            )
            
            y_ctrl += 52
        
        # ---------------- BOTÃO VOLTAR ----------------
        pygame.draw.rect(tela, (30,30,60), botao_voltar, border_radius=14)
        pygame.draw.rect(tela, (120,180,255), botao_voltar, 2, border_radius=14)
        txt_btn = fonte.render("VOLTAR", True, (180,220,255))
        tela.blit(
            txt_btn,
            (botao_voltar.centerx - txt_btn.get_width()//2,
             botao_voltar.centery - txt_btn.get_height()//2)
        )
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    volume_geral = max(0, volume_geral - 0.05)
                    atualizar_volumes()
                if event.key == pygame.K_RIGHT:
                    volume_geral = min(1, volume_geral + 0.05)
                    atualizar_volumes()
                if event.key == pygame.K_ESCAPE:
                    rodando = False
            
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if botao_voltar.collidepoint(event.pos):
                    rodando = False
                
        pygame.display.update()
        clock.tick(60)
       
    
# ---------------- PARTICULAS DA TRANSIÇÃO ----------------
class Particula:
    def __init__(self):
        self.x = random.randint(0, LARGURA)
        self.y = random.randint(0, ALTURA)
        self.vel = random.uniform(4, 9)
        self.tam = random.randint(2, 4)

    def update(self):
        self.y += self.vel
        if self.y > ALTURA:
            self.x = random.randint(0, LARGURA)
            self.y = 0

    def draw(self, surf):
        pygame.draw.circle(surf, BRANCO, (int(self.x), int(self.y)), self.tam)
        
class EstrelaExplosao:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.vx = random.uniform(-6, 6)
        self.vy = random.uniform(-6, 6)
        self.life = 40
        self.tam = random.randint(2,4)
        
    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1 
        
    def draw(self):
        pygame.draw.circle(
            tela,
            (255,255,255),
            (int(self.x), int(self.y)),
            self.tam
        )


def transicao_particulas(tela):
    particulas = [Particula() for _ in range(120)]

    for _ in range(45):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
        tela.fill((5, 5, 20))
        for p in particulas:
            p.update()
            p.draw(tela)
            
        pygame.display.update()
        pygame.time.delay(16)

def menu_inicial():
    fonte_titulo = pygame.font.SysFont("orbitron", 70, bold=True)
    fonte_opcao = pygame.font.SysFont("arial", 32, bold=True)
    
    #--------- MÚSICA DO MENU -------- 
    pygame.mixer.music.load("astromusic.mp3")
    pygame.mixer.music.set_volume(0.4)
    pygame.mixer.music.play(-1) # loop infinito da música
    
    #---------- ESTRELAS EM PARALLAX ---------- 
    # Camada 1 - estrelas lentas
    estrelas_lentas = [[random.randint(0, LARGURA), random.randint(0, ALTURA)] for _ in range(80)]
    # Camada 2 - estrelas rápidas
    estrelas_rapidas = [[random.randint(0, LARGURA), random.randint(0, ALTURA)] for _ in range(50)]
    
    #--------- PLANETA AMARELO ---------- 
    planeta_x = -200
    planeta_y = ALTURA - 150
    planeta_vel = 0.3

    while True:
        tela.fill((5, 5, 20))

        # -------- ANIMAÇÃO DO PLANETA ----------
        planeta_x += planeta_vel
        if planeta_x > LARGURA + 200:
            planeta_x = -300
            planeta_y = random.randint(200, ALTURA - 80)

        pygame.draw.circle(tela, (200,180,40), (int(planeta_x), planeta_y), 180)
        pygame.draw.circle(tela, (255,230,90), (int(planeta_x), planeta_y), 150)

        # -------- ESTRELAS -----------
        # Lentas
        for s in estrelas_lentas:
            pygame.draw.circle(tela, (200,200,255), (s[0], s[1]), 2)
            s[1] += 1
            if s[1] > ALTURA:
                s[0] = random.randint(0, LARGURA)
                s[1] = 0
                
        # Rápidas
        for s in estrelas_rapidas:
            pygame.draw.circle(tela, (255,255,255), (s[0], s[1]), 2)
            s[1] += 3 
            if s[1] > ALTURA:
                s[0] = random.randint(0, LARGURA)
                s[1] = 0

        # -------- TÍTULO ----------
        
        titulo = fonte_titulo.render("ASTRO JUMP", True, (170,200,255))
        sombra = fonte_titulo.render("ASTRO JUMP", True, (40,40,80))
        
        tela.blit(sombra, (LARGURA//2 - titulo.get_width()//2 + 4, 104))
        tela.blit(titulo, (LARGURA//2 - titulo.get_width()//2, 100))

        # ---------- BOTÕES ----------
        botao1 = pygame.Rect(LARGURA//2 - 150, 300, 300, 70)
        botao2 = pygame.Rect(LARGURA//2 - 150, 400, 300, 70)
        botao3 = pygame.Rect(LARGURA//2 - 150, 500, 300, 70)
        botao_config = pygame.Rect(LARGURA - 60, 20, 40, 40)

        pygame.draw.rect(tela, (40,40,70), botao1.inflate(10,10), border_radius=15)
        pygame.draw.rect(tela, (40,40,70), botao2.inflate(10,10), border_radius=15)
        pygame.draw.rect(tela, (40,40,70), botao3.inflate(10,10), border_radius=15)
        pygame.draw.circle(tela, (40,40,70), botao_config.center, 20)


        pygame.draw.rect(tela, (20,20,40), botao1, border_radius=15)
        pygame.draw.rect(tela, (20,20,40), botao2, border_radius=15)
        pygame.draw.rect(tela, (20,20,40), botao3, border_radius=15)
        pygame.draw.circle(tela, (120, 180, 255), botao_config.center, 18, 2)

        texto1 = fonte_opcao.render("1 JOGADOR", True, (120,180,255))
        texto2 = fonte_opcao.render("2 JOGADORES", True, (255,120,120))
        texto3 = fonte_opcao.render("RANKING", True, (255,200,100))
        
        tela.blit(texto1, (botao1.x + 55, botao1.y + 20))
        tela.blit(texto2, (botao2.x + 35, botao2.y + 20))
        tela.blit(texto3, (botao3.x + 75, botao3.y + 20))
        desenhar_engrenagem(botao_config.centerx, botao_config.centery, 13, (200, 200, 255))

        # -------- CLIQUE DO MOUSE --------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit() 
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1: 
                if botao1.collidepoint(event.pos): 
                    som_select.play() 
                    pygame.mixer.music.stop() 
                    transicao_particulas(tela) 
                    limpar_eventos() 
                    return 1

                if botao2.collidepoint(event.pos): 
                    som_select.play() 
                    pygame.mixer.music.stop() 
                    transicao_particulas(tela) 
                    limpar_eventos() 
                    return 2
                
                if botao3.collidepoint(event.pos):
                    som_select.play()
                    tela_ranking()
                    
                if botao_config.collidepoint(event.pos):
                    tela_configuracoes()
   

        pygame.display.update()
        clock.tick(60)
        
        
def transicao_fade():
    fade_surface = pygame.Surface((LARGURA, ALTURA))
    fade_surface.fill((0,0,0))
    
    for alpha in range(0,255,8):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
        fade_surface.set_alpha(alpha)
        tela.blit(fade_surface, (0,0))
        pygame.display.update()
        clock.tick(60)

def game_over(p1_score,p2_score,modo):
    fonte_grande = pygame.font.SysFont("Arial", 70, bold=True)
    fonte_media = pygame.font.SysFont("Arial", 32, bold=True)

    pygame.mixer.music.load("gameover.mp3")
    pygame.mixer.music.set_volume(0.4)
    pygame.mixer.music.play()

    particulas = []
    for _ in range(70):
        particulas.append([
            random.randint(0, LARGURA),
            random.randint(0, ALTURA),
            random.randint(2, 5),
            random.uniform(0.2, 1.1)
        ])

    fade = 255

    # BOTÕES CRIADOS UMA VEZ
    botao_restart = pygame.Rect(LARGURA//2 - 150, 330, 300, 70)
    botao_menu = pygame.Rect(LARGURA//2 - 150, 420, 300, 70)

    while True:
        tela.fill((8, 8, 20))

        for part in particulas:
            pygame.draw.circle(tela, (100, 100, 255), (int(part[0]), int(part[1])), part[2])
            part[1] += part[3]
            if part[1] > ALTURA:
                part[0] = random.randint(0, LARGURA)
                part[1] = -5

        titulo = fonte_grande.render("GAME OVER", True, (255, 120, 120))
        tela.blit(titulo, (LARGURA//2 - titulo.get_width()//2, 100))

        txt_p1 = fonte_media.render(f"Jogador 1: {p1_score}", True, (255, 220, 120))
        tela.blit(txt_p1, (LARGURA//2 - txt_p1.get_width()//2, 250))

        if modo == 2:
            txt_p2 = fonte_media.render(f"Jogador 2: {p2_score}", True, (255, 130, 130))
            tela.blit(txt_p2, (LARGURA//2 - txt_p2.get_width()//2, 290))

        pygame.draw.rect(tela, (20, 20, 40), botao_restart, border_radius=15)
        pygame.draw.rect(tela, (20, 20, 40), botao_menu, border_radius=15)

        tela.blit(fonte_media.render("REINICIAR", True, (120, 180, 255)),
                  (botao_restart.x + 70, botao_restart.y + 20))
        tela.blit(fonte_media.render("MENU PRINCIPAL", True, (255, 120, 120)),
                  (botao_menu.x + 20, botao_menu.y + 20))

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if botao_restart.collidepoint(event.pos):
                    pygame.mixer.music.stop()
                    return "restart"

                if botao_menu.collidepoint(event.pos):
                    pygame.mixer.music.stop()
                    return "menu"

        if fade > 0:
            fade_surface = pygame.Surface((LARGURA, ALTURA))
            fade_surface.set_alpha(fade)
            fade_surface.fill((0, 0, 0))
            tela.blit(fade_surface, (0, 0))
            fade -= 6

        pygame.display.update()
        clock.tick(60)
        
        
        
def limpar_eventos():
    pygame.event.clear()


#-----------------------------
# O GAME
#----------------------------
def game(modo):
    
    recorde = recorde_do_ranking()
    
    
    # Fundo: Nebulosa
    nebulosa = []
    for _ in range(45):
        x = random.randint(0, LARGURA)
        y = random.randint(0, ALTURA)
        vel = random.uniform(0.1, 0.35)
        tamanho = random.randint(2, 4)
        cor = (
            random.randint(100, 150),
            random.randint(50, 80),
            random.randint(150, 220)
        )
        nebulosa.append([x, y, vel, tamanho, cor])
        
    # Variaveis do jogo
    gravidade = 0.7
    forca_pulo = -10
    velocidade_astro1 = 0
    velocidade_astro2 = 0
    astro1_x = 60
    astro1_y = ALTURA // 3
    astro2_x = 140
    astro2_y = ALTURA // 3
    
    # Obstáculos
    largura_asteroide = 60
    altura_asteroide = random.randint(100, 400)
    distancia_base = 210
    distancia_min = 145
    distancia = distancia_base
    velocidade_base = 4
    velocidade_asteroide = velocidade_base
    asteroide_x = LARGURA
    pontuacao1 = 0
    pontuacao2 = 0
    vivo1 = True
    vivo2 = True
    
    mostrar_fase_timer = 0
    fonte_fase = pygame.font.SysFont("Arial", 46, bold=True)

    # Fonte
    fonte = pygame.font.SysFont("Arial", 26, bold=True)
    
    fase = 1

    # Loop Principal
    rodando = True

    while rodando:
        clock.tick(60)
        
        # Fundo por fase
        if fase == 1:
            tela.fill((10, 10, 40))
        elif fase == 2:
            tela.fill((0, 0, 0))
        elif fase == 3:
            tela.fill((8, 150, 255))
        elif fase == 4:
            tela.fill((10, 10, 40))
        else:
            tela.fill((20, 0, 40))
        
        # Fundo Nebulosa
        for n in nebulosa:
            pygame.draw.circle(tela, n[4], (int(n[0]), int(n[1])), n[3])
            n[1] += n[2]
            if n[1] > ALTURA:
                n[0] = random.randint(0, LARGURA)
                n[1] = -10
    
        # Eventos
        for evento in pygame.event.get(): 
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_SPACE and vivo1:
                    velocidade_astro1 = forca_pulo
                    som_jump.play()
                    
                if evento.key == pygame.K_w and vivo2:
                    velocidade_astro2 = forca_pulo
                    som_jump.play()
            
        # Movimento do Sol (gravidade e posição)
        if vivo1:
            velocidade_astro1 += gravidade
            astro1_y += velocidade_astro1
        if vivo2:
            velocidade_astro2 += gravidade
            astro2_y += velocidade_astro2

        # Se sair da tela (por cima ou por baixo), o jogador morre
        # (antes ficava "preso" na borda e nunca perdia)
            
        # Dificuldade Progressiva
        # quanto maior a pontuação, mais rápido e mais apertado fica
        maior_pontuacao_atual = max(pontuacao1, pontuacao2)
        velocidade_asteroide = velocidade_base + (maior_pontuacao_atual * 0.15)
        
        # limite pra não ficar impossivel
        if velocidade_asteroide > 13:
            velocidade_asteroide = 13
            
        # o corredor entre os asteroides vai encolhendo aos poucos
        distancia = distancia_base - int(maior_pontuacao_atual * 0.7)
        if distancia < distancia_min:
            distancia = distancia_min
            
        # Movimento do Asteroide
        asteroide_x -= velocidade_asteroide
        if asteroide_x < -largura_asteroide:
            asteroide_x = LARGURA
            altura_asteroide = random.randint(100, 400)
            if vivo1:
                pontuacao1 += 1 
            if vivo2:
                pontuacao2 += 1 
        
        # Desenhar objetos
        for r in range(35,75,8):
            alpha = (r - 35) * 3 
            pygame.draw.circle(
                tela,
                (150 + alpha, 100, 220),
                (int(asteroide_x + largura_asteroide/2), altura_asteroide - 20),
                r,
                2 
            )
            
            for r in range(35,75,8):
                alpha = (r - 35) * 3 
                pygame.draw.circle(
                    tela,
                    (150 + alpha, 50, 200),
                    (int(asteroide_x + largura_asteroide/2), altura_asteroide + distancia + 20),
                    r,
                    2 
                )
            
         
        # Desenhar Jogadores
        if vivo1:
            brilho = abs(int(10 * (pygame.time.get_ticks() % 1000) / 1000 -5))
            pygame.draw.circle(tela, (255,230,80), (astro1_x, int(astro1_y)), 22 + brilho)
            pygame.draw.circle(tela, (255,180,40), (astro1_x, int(astro1_y)), 18)
        if modo == 2 and vivo2:
            brilho2 = abs(int(10 * (pygame.time.get_ticks() % 900) / 900 - 5))
            pygame.draw.circle(tela, (255,70,70), (astro2_x, int(astro2_y)), 22 + brilho2)
            pygame.draw.circle(tela, (200,20,20), (astro2_x, int(astro2_y)), 18)
         
        # Pontuação
        texto1 = fonte.render(f"Jogador 1: {pontuacao1}", True, AMARELO)
        tela.blit(texto1, (10,10))
        
        if modo == 2:
            texto2 = fonte.render(f"Jogador 2: {pontuacao2}", True, VERMELHO)
            tela.blit(texto2, (LARGURA - texto2.get_width() - 10, 10))
            
        texto_recorde = fonte.render(
            f"Recorde: {recorde}",
            True,
            (255,200,100)
        )
        tela.blit(texto_recorde, (LARGURA//2 - texto_recorde.get_width()//2, 10))
        
        # Sistema de fase
        maior_pontuacao = max(pontuacao1, pontuacao2)
        nova_fase = maior_pontuacao // 20 + 1
        
        if nova_fase != fase:
            fase = nova_fase
            mostrar_fase_timer = 80
            som_select.play()
            
        if mostrar_fase_timer > 0:
            txt_fase = fonte_fase.render(f"FASE {fase}", True, (255,255,255))
            sombra_fase = fonte_fase.render(f"FASE {fase}", True, (0,0,0))
            tela.blit(sombra_fase, (LARGURA//2 - txt_fase.get_width()//2 + 3, ALTURA//2 - 147))
            tela.blit(txt_fase, (LARGURA//2 - txt_fase.get_width()//2, ALTURA//2 - 150))
            mostrar_fase_timer -= 1
         
         
        # Colisão
        vortice_topo = pygame.Rect(
            asteroide_x,
            altura_asteroide - 60,
            largura_asteroide,
            100
        )
        
        vortice_baixo = pygame.Rect(
            asteroide_x,
            altura_asteroide + distancia - 20,
            largura_asteroide,
            100
        )
        
        rect_astro1 = pygame.Rect(astro1_x - 15, astro1_y - 15, 30, 30)
        rect_astro2 = pygame.Rect(astro2_x - 15, astro2_y - 15, 30, 30)
         
        # jogador 1
        if vivo1:
            if rect_astro1.colliderect(vortice_topo) or rect_astro1.colliderect(vortice_baixo):
                vivo1 = False
                
            if astro1_y > ALTURA or astro1_y < 0:
                vivo1 = False
                
        # jogador 2
        if modo == 2 and vivo2:
            if rect_astro2.colliderect(vortice_topo) or rect_astro2.colliderect(vortice_baixo):
                vivo2 = False
                
            if astro2_y > ALTURA or astro2_y < 0:
                vivo2 = False
                 
        # Se ambos morrerem, acaba o jogo
        if not vivo1 and (modo == 1 or not vivo2):
            rodando = False
        if modo == 2 and not vivo1 and not vivo2:
            rodando = False
             
        pygame.display.update()
    
    # Atualizar recorde
    global novo_recorde
    melhor = max(pontuacao1, pontuacao2)
    


    # Retorna pontuações para serem usadas fora da função
    return pontuacao1, pontuacao2

#------------------------------
# EXECUÇÃO INICIAL
#------------------------------
while True:
    limpar_eventos()
    modo = menu_inicial()
    
    nickname = "PLAYER"
    
    if modo == 1: 
        nickname = tela_nickname()
    
    transicao_particulas(tela)
    pygame.time.delay(300)
    recorde_antes = recorde_do_ranking()

    while True:
        p1_score, p2_score = game(modo)
        melhor = max(p1_score, p2_score)
        
        if melhor > recorde_antes:
            som_new_record.play()
            explosao_estrelas()
            
        if modo == 1: 
            salvar_ranking(nickname, melhor)
        
        limpar_eventos()
        resultado = game_over(p1_score, p2_score, modo)
        limpar_eventos()

        if resultado == "restart":
            continue   # reinicia o jogo no mesmo modo

        elif resultado == "menu":
            break      # volta para o menu inicial