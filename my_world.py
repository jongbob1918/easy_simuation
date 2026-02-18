import pygame
import math
import numpy as np

# Define constants
d_width = 1290
d_height = 760
resolution = 5
black = (0, 0, 0)
white = (255, 255, 255)
red  = (255, 0, 0)
map_init = np.zeros((d_height // resolution, d_width // resolution))
map_init[100//resolution :200//resolution, 300//resolution:400//resolution] = 1
SCAN_DOT = 3
SCAN_ANGLE_WIDTH  = 5

def rotate_2d(point, theta):
    c, s = np.cos(theta), np.sin(theta)
    R = np.array([[c, s], [ -s, c]])
    rotated_matrix  = point @ R.T
    return rotated_matrix

class robot:
    def __init__(self, x, y, theta):
        self.x = x
        self.y = y
        self.theta = theta
        self.robot_type = "box" # circle, box, triangle
        self.body_color = (125, 125, 125)
        self.body_size = 40
        self.heading_length = self.body_size *0.7
        self.heading_width = self.body_size // 5
        self.heading_color = (255, 0, 0)
        self.v_left_max = 1.0
        self.v_right_max = 1.0
        
    def draw_robot(self, screen):
        h = self.heading_width
        w = self.heading_length
        points = [(w/2, -h/2), (w, -h/2), (w, h/2), (w/2, h/2)]
        rotated_matrix = rotate_2d(points, self.theta)
        translated_matrix = [(self.x + x, self.y + y) for x, y in rotated_matrix]
        pygame.draw.polygon(screen, self.heading_color, translated_matrix)
        
        if self.robot_type == "box":
            w = self.body_size
            h = self.body_size
            points = [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]
            rotated_matrix = rotate_2d(points, self.theta)
            translated_matrix = [(self.x + x, self.y + y) for x, y in rotated_matrix]
            pygame.draw.polygon(screen, self.body_color, translated_matrix)

        elif  self.robot_type == "triangle":
            w = self.body_size
            h = self.body_size * math.sqrt(3) / 2
            points = [(h * 2/3, 0), (-h * 1/3, -w / 2), (-h * 1/3, w / 2)]
            rotated_matrix = rotate_2d(points, self.theta)
            translated_matrix = [(self.x + x, self.y + y) for x, y in rotated_matrix]
            pygame.draw.polygon(screen, self.body_color, translated_matrix)

        elif self.robot_type == "circle":
            pygame.draw.circle(screen, self.body_color, (self.x, self.y), self.body_size // 2)

    def is_not_collided(self, x, y):
        
        if 0 < x < d_width and 0 < y < d_height and map_init[int(y // resolution), int(x // resolution)] == 0:
            return True
        else:
            return False

    def diff_drive(self, v_left, v_right):
        self.v = (v_left + v_right) / 2.0
        self.w = (v_right - v_left) / self.body_size
        self.theta += self.w * 0.1

    def update_position(self):
        x = self.x
        y = self.y
        x += self.v * math.cos(self.theta)
        y -= self.v * math.sin(self.theta)
        return x, y
    
    def move(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP]:
            self.diff_drive(self.v_left_max, self.v_right_max)
            x, y = self.update_position()
            if self.is_not_collided(x, y):
                self.x = x
                self.y = y

        if keys[pygame.K_DOWN]:
            self.diff_drive(-self.v_left_max, -self.v_right_max)
            x, y = self.update_position()
            if self.is_not_collided(x, y):
                self.x = x
                self.y = y

        if keys[pygame.K_LEFT]:
            self.diff_drive(-self.v_left_max, self.v_right_max)

        if keys[pygame.K_RIGHT] :
            self.diff_drive(self.v_left_max, -self.v_right_max)
    
    def scan_target(self, theta):
        no_target = True
        x, y = self.x, self.y
        while no_target:  
            if self.is_not_collided(x, y) == False:
                no_target = False
                return x, y
            else:
                x += resolution * math.cos(theta)
                y += resolution * - math.sin(theta)

    def scanning(self, screen):
        tar_list = []
        theta = self.theta
        scan_step = 0
        while scan_step <= 360: 
            tar_x, tar_y = self.scan_target(theta)
            tar_list.append([tar_x, tar_y])
            theta += math.radians(SCAN_ANGLE_WIDTH) 
            scan_step +=  SCAN_ANGLE_WIDTH
        for x, y in tar_list:
            pygame.draw.circle(screen, red, (x, y), SCAN_DOT )

def draw_grid(screen):
    screen.fill(white)
    for i in range (0 + resolution, d_width, resolution):
        pygame.draw.line(screen, black , (i, 0), (i, d_height), 1)
    for i in range (0 + resolution, d_height, resolution):
        pygame.draw.line(screen, black , (0, i), (d_width, i), 1)

def update_map(screen):
    draw_grid(screen)
    for i in range(map_init.shape[0]):
        for j in range(map_init.shape[1]):
            if map_init[i, j] == 1:
                pygame.draw.rect(screen, (black), (j * resolution, i * resolution, resolution, resolution))


def main():
    pos_x = 100
    pos_y = 100
    pos_theta = 0
    pygame.init()
    screen = pygame.display.set_mode((d_width, d_height))
    pygame.display.set_caption("Robot Simulation")
    running = True
    robot1 = robot(pos_x, pos_y, pos_theta)

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        update_map(screen)
        robot1.move()
        robot1.draw_robot(screen)
        robot1.scanning(screen)
        pygame.display.update()
    pygame.quit()


if __name__ == "__main__":
    main()