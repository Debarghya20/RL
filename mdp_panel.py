import pygame

PANEL_W  = 340
BG_COLOR = (20, 20, 30)
LINE_COL = (70, 70, 90)
WHITE    = (235, 235, 235)
DIM      = (140, 140, 160)
YELLOW   = (255, 215, 50)
GREEN    = (80,  210, 100)
RED      = (210, 80,  80)
GREY     = (160, 160, 160)
BLUE     = (80,  160, 255)


class MDPPanel:

    def __init__(self, screen, panel_x, height=500):
        self.screen     = screen
        self.x          = panel_x
        self.h          = height
        self.gamma      = 0.9
        self.G          = 0.0
        self.trajectory = []
        self.prev_steps = 0
        self.dragging   = False

        self.slider = pygame.Rect(self.x + 14, 295, PANEL_W - 28, 14)

        pygame.font.init()
        self.f_title = pygame.font.SysFont("Segoe UI", 22, bold=True)
        self.f_body  = pygame.font.SysFont("Segoe UI", 19)
        self.f_small = pygame.font.SysFont("Segoe UI", 16)

    def draw(self, env):
        self._check_new_step(env)
        self._draw_background()
        self._draw_mdp_info(env)
        self._draw_slider()
        self._draw_trajectory()

    # --- Step detection ---

    def _check_new_step(self, env):
        # for a new valid step to have occurred, the environment's step count must have increased and there must be a valid last action
        if env.steps == self.prev_steps:
            return
        if env.last_action is None:
            return

        t = len(self.trajectory)

        # Eq 3.8: each reward discounted by gamma^t
        # gamma^t shrinks as t grows so later rewards are worth less
        discount     = self.gamma ** t
        contribution = discount * env.last_reward
        self.G       = self.G + contribution

        entry = {
            't': t,
            's': env.prev_state,
            'a': env.last_action[0].upper(),
            'r': env.last_reward,
            'G': round(self.G, 3),
        }
        self.trajectory.append(entry)
        self.prev_steps = env.steps

    def reset(self):
        # new episode — clear trajectory and return to initial state
        self.G          = 0.0
        self.trajectory = []
        self.prev_steps = 0

    # --- Background --- 

    def _draw_background(self):
        pygame.draw.rect(self.screen, BG_COLOR,
                         (self.x, 0, PANEL_W, self.h))
        pygame.draw.line(self.screen, LINE_COL,
                         (self.x, 0), (self.x, self.h), 1)

    # --- MDP Info section ---

    def _draw_mdp_info(self, env):
        x = self.x + 14

        # Title
        self._blit("MDP", x, 10, YELLOW, self.f_title)
        self._line(36)

        # State S_t — agent observes current state 
        self._blit("State  S",    x,       44, DIM,   self.f_small)
        self._blit(str(env.state), x + 130, 44, YELLOW, self.f_body)

        # Action A_t — chosen by policy 
        self._blit("Action A",    x,       72, DIM,   self.f_small)
        if env.last_action is None:
            action_text = "—"
        else:
            action_text = env.last_action.upper()
        self._blit(action_text,   x + 130, 72, WHITE,  self.f_body)

        # Reward R_{t+1} — returned by environment
        self._blit("Reward R",    x,       100, DIM,  self.f_small)
        if env.last_reward > 0:
            reward_color = GREEN
        elif env.last_reward < 0:
            reward_color = RED
        else:
            reward_color = GREY
        self._blit(f"{env.last_reward:+d}", x + 130, 100, reward_color, self.f_body)

        self._line(128)

        # Return G — discounted cumulative reward 
        self._blit("Return G(γ)", x,       136, DIM,  self.f_small)
        if self.G > 0:
            g_color = GREEN
        elif self.G < 0:
            g_color = RED
        else:
            g_color = GREY
        self._blit(f"{self.G:.3f}", x + 130, 136, g_color, self.f_body)

        # Steps n — the exponent used in gamma^n
        self._blit("Steps  n",    x,       164, DIM,  self.f_small)
        self._blit(str(env.steps), x + 130, 164, WHITE, self.f_body)

        # p(s'|s,a) = 1.0 — deterministic MDP (Eq 3.2)
        self._blit("p(s'|s,a)",   x,       192, DIM,  self.f_small)
        self._blit("1.0  (deterministic)", x + 130, 192, GREY, self.f_small)

        self._line(218)

    # --- Gamma slider ---

    def _draw_slider(self):
        x = self.x + 14

        # gamma controls how much future rewards are valued compared to immediate rewards (0 ≤ γ ≤ 1)

        self._blit("Discount  γ",    x,            226, DIM,    self.f_small)
        self._blit(f"{self.gamma:.2f}", x + 180,   226, YELLOW, self.f_body)
        self._blit("0",               x,            250, DIM,    self.f_small)
        self._blit("1",               x + PANEL_W - 34, 250, DIM, self.f_small)

        # Draw slider track
        sr = self.slider
        pygame.draw.rect(self.screen, (55, 55, 75), sr, border_radius=6)

        # Draw filled portion — shows current gamma visually
        fill_width = int(sr.width * self.gamma)
        fill_rect  = pygame.Rect(sr.x, sr.y, fill_width, sr.height)
        pygame.draw.rect(self.screen, BLUE, fill_rect, border_radius=6)

        # Draw thumb circle at current gamma position
        thumb_x = sr.x + fill_width
        thumb_y = sr.y + sr.height // 2
        pygame.draw.circle(self.screen, WHITE, (thumb_x, thumb_y), 9)

        self._line(328)

    # --- Trajectory section ---

    def _draw_trajectory(self):
        x = self.x + 14

        # Trajectory = S0,A0,R1,S1,A1,R2,... from Eq 3.1
        self._blit("Trajectory", x, 336, YELLOW, self.f_title)
        self._blit("t  | State  |A| R  |  G", x, 362, DIM, self.f_small)
        self._line(380)

        ROW_H    = 19
        y_start  = 384
        max_rows = (self.h - y_start - 10) // ROW_H

        # Show only the rows that fit — scroll to latest
        if len(self.trajectory) > max_rows:
            visible = self.trajectory[-max_rows:]
        else:
            visible = self.trajectory

        y = y_start
        for entry in visible:
            # Row color reflects reward — positive/negative/zero
            if entry['r'] > 0:
                row_color = GREEN
            elif entry['r'] < 0:
                row_color = RED
            else:
                row_color = GREY

            t_str = f"{entry['t']:2d}"
            s_str = f"{str(entry['s']):7s}"
            a_str = entry['a']
            r_str = f"{entry['r']:+2d}"
            g_str = f"{entry['G']:7.3f}"

            line = t_str + " |" + s_str + "|" + a_str + "|" + r_str + " |" + g_str
            self._blit(line, x, y, row_color, self.f_small)
            y = y + ROW_H

    #--- Helpers ---

    def _blit(self, text, x, y, color=WHITE, font=None):
        if font is None:
            font = self.f_body
        surface = font.render(text, True, color)
        self.screen.blit(surface, (x, y))

    def _line(self, y):
        start = (self.x + 8,          y)
        end   = (self.x + PANEL_W - 8, y)
        pygame.draw.line(self.screen, LINE_COL, start, end, 1)

    #--- Event handler ---

    def handle_event(self, event):
        sr = self.slider

        if event.type == pygame.MOUSEBUTTONDOWN:
            if sr.collidepoint(event.pos):
                self.dragging = True

        elif event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False

        elif event.type == pygame.MOUSEMOTION:
            if self.dragging:
                relative_x    = event.pos[0] - sr.x
                raw_gamma     = relative_x / sr.width
                clamped_gamma = max(0.0, min(1.0, raw_gamma))
                self.gamma    = round(clamped_gamma, 2)

                # Changing gamma changes how every past reward is weighted
                # so we recompute G for the entire trajectory
                new_G = 0.0
                for entry in self.trajectory:
                    new_G = new_G + (self.gamma ** entry['t']) * entry['r']
                self.G = round(new_G, 4)
